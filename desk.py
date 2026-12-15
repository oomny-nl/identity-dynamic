"""One disposable local workbench. Only fixed synthetic actions are accepted."""

from datetime import UTC, datetime, timedelta
from pathlib import Path
from threading import Lock
from typing import Literal

from fastapi import FastAPI, Header, HTTPException, Response
from fastapi.responses import HTMLResponse
from fastapi.testclient import TestClient

from demo import Session, create_api, tool_call
from principals import authenticate
from relations import Relations

Action = Literal["open", "delegate", "risk", "write", "review", "leave", "reset"]


class Desk:
    """Control the lab signals without accepting user-supplied permissions."""

    def __init__(self) -> None:
        self.session = Session(principal=authenticate("caseworker-7"))
        self.agent = authenticate("agent-4")
        store = Relations()
        now = datetime.now(UTC)
        for actor in (self.session.principal, self.agent):
            store.grant(actor, "C-17", now, now + timedelta(hours=1))
        self.api = create_api(self.session, store)
        self.client = TestClient(self.api)
        self.opened = False

    def snapshot(self) -> dict:
        return {
            "actor": self.session.principal,
            "device": self.session.device,
            "active": self.session.owner_active,
            "opened": self.opened,
            "notes": len(self.api.state.notes),
        }

    async def perform(self, action: Action) -> dict:
        """Forward reads and writes to the original tool, including refused attempts."""
        if action == "open":
            reply = await tool_call(self.client, "C-17", "read")
            self.opened = reply["status"] == 200
            return reply
        if not self.opened:
            raise HTTPException(409, "Open the case first")
        if action == "delegate":
            self.session.principal = self.agent
            return await tool_call(self.client, "C-17", "read")
        if action == "write":
            return await tool_call(self.client, "C-17", "write_note")
        if action == "leave":
            self.session.owner_active = False
        elif action in {"risk", "review"}:
            self.session.device = "review" if action == "risk" else "compliant"
        return {"status": None, "rule": action}


def create_desk() -> FastAPI:
    """Create one local synthetic workspace, shared by tabs until restart."""
    app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
    lock = Lock()
    desk = Desk()

    @app.get("/", response_class=HTMLResponse)
    def home():
        return Path(__file__).with_name("desk.html").read_text(encoding="utf-8")

    @app.get("/state")
    async def state():
        return desk.snapshot()

    @app.post("/step/{action}")
    async def step(action: Action, response: Response, x_lab: str = Header()) -> dict:
        nonlocal desk
        if x_lab != "lindevoort":
            raise HTTPException(400, "Use the local case desk")
        if not lock.acquire(blocking=False):
            raise HTTPException(409, "Wait for the current decision")
        try:
            if action == "reset":
                desk = Desk()
                return desk.snapshot()
            result = await desk.perform(action)
            response.status_code = result["status"] or 200
            return {**desk.snapshot(), **result}
        finally:
            lock.release()

    return app
