"""Policy enforcement in the case API. The workstation signal is synthetic."""

import asyncio
import json
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from fastapi import FastAPI, Response
from fastapi.testclient import TestClient
from mcp import Client
from mcp.server import MCPServer

from evidence import Decision, Evidence
from principals import authenticate
from relations import Relations, post


@dataclass
class Session:
    device: str = "compliant"
    owner_active: bool = True
    principal: str = "caseworker-7"


def create_api(session: Session, store: Relations) -> FastAPI:
    """Bind the simulated authenticated session on the server side."""
    api = FastAPI()
    api.state.notes = []

    @api.post("/cases/{case}/{action}")
    def act(case: str, action: str, response: Response) -> dict:
        assigned = store.check(session.principal, case, datetime.now(UTC))
        context = {
            "assigned": assigned,
            "action": action,
            "device": session.device,
            "owner_active": session.owner_active,
        }
        result = post("http://policy:8181/v1/data/municipality/decision", {"input": context})[
            "result"
        ]
        if (
            result == {"allowed": True, "rule": "assigned_and_compliant"}
            and result["allowed"] is True
        ):
            if action == "write_note":
                api.state.notes.append(case)
        elif result == {"allowed": False, "rule": "review_required"} and result["allowed"] is False:
            response.status_code = 403
        else:
            raise ValueError("Invalid policy response")
        return result

    return api


async def tool_call(client: TestClient, case: str, action: str) -> dict:
    """The MCP tool forwards only the resource and operation to the case API."""
    server = MCPServer("Lindevoort")

    @server.tool()
    def case_action(case_id: str, operation: str) -> str:
        """Read a case or save a note within the delegated scope."""
        response = client.post(f"/cases/{case_id}/{operation}")
        if response.status_code not in (200, 403):
            raise RuntimeError(f"Case API returned {response.status_code}")
        return json.dumps({"status": response.status_code, "rule": response.json()["rule"]})

    async with Client(server) as agent:
        result = await agent.call_tool("case_action", {"case_id": case, "operation": action})
        if result.is_error or len(result.content) != 1:
            raise RuntimeError("The case tool did not return one decision")
        return json.loads(getattr(result.content[0], "text", ""))


def run() -> None:
    log = Evidence("identity-dynamic")
    session = Session(principal=authenticate("caseworker-7"))
    store = Relations()
    now = datetime.now(UTC)
    end = now + timedelta(hours=1)
    for actor in ("caseworker-7", "agent-4"):
        store.grant(actor, "C-17", now, end)
    api = create_api(session, store)
    client = TestClient(api)

    def call(action: str, expected: bool, en: str, nl: str, case: str = "C-17") -> None:
        reply = asyncio.run(tool_call(client, case, action))
        result = Decision(
            session.principal,
            action,
            case,
            reply["status"] == 200,
            reply["rule"],
            valid_until=end.isoformat(),
        )
        log.record(result, expected, en, nl)

    call(
        "read", True, "The caseworker opens the assigned case.", "De medewerker opent het dossier."
    )
    session.principal = authenticate("agent-4")
    call("read", True, "The agent reads the same case.", "De agent leest hetzelfde dossier.")
    call(
        "read",
        False,
        "Another case is out of scope.",
        "Een ander dossier valt buiten de opdracht.",
        "C-18",
    )
    session.device = "review"
    call(
        "write_note",
        False,
        "Device risk changed. Reassess before writing.",
        "Werkplekrisico gewijzigd. Herbeoordeling nodig.",
    )
    session.device = "compliant"
    call(
        "write_note",
        True,
        "Reassessment complete. One note saved.",
        "Herbeoordeling afgerond. Eén notitie opgeslagen.",
    )
    session.owner_active = False
    call(
        "write_note",
        False,
        "The owner left. The agent has to stop.",
        "De eigenaar is uit dienst. De agent stopt.",
    )
    if api.state.notes != ["C-17"]:
        raise RuntimeError("Unexpected case mutation")


if __name__ == "__main__":
    run()
