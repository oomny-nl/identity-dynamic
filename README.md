# Can an agent still write after a device risk change?

[Nederlands](README.nl.md)

[Watch the local replay · 64 s](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-dynamic.en.mp4)
· [Read the transcript](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-dynamic.en.json)

A caseworker and an assistant open the same case. The device needs review before the assistant can save a note. Count the writes after the review and after offboarding.

![Local outcomes in order · identity-dynamic](walkthrough.en.gif)

## Run the case

```sh
make demo
make test
make down
```

Requires Docker Compose and Make. The first build downloads images and packages. Every case uses synthetic data.

## Architecture and limits

```mermaid
flowchart LR
    A["Keycloak"] --> B["MCP"] --> C["FastAPI"] --> D["OpenFGA + OPA"] --> E["case file"]
```

The workstation signals, owner state and human roles are simulated. The case API uses FastAPI's in-process test client. MCP invokes the tool in memory. OpenFGA checks the case assignment and OPA evaluates the current context on every call.

Keycloak service accounts stand in for the actors, including people. The demo container is trusted with the entire disposable realm.

## Local test results

The local run passed 7 tests and produced these decisions.

```text
01  ALLOW  The caseworker opens the assigned case.
02  ALLOW  The agent reads the same case.
03  DENY   Another case is out of scope.
04  DENY   Device risk changed. Reassess before writing.
05  ALLOW  Reassessment complete. One note saved.
06  DENY   The owner left. The agent has to stop.
```

Use `FORMAT=json make demo` for one JSON record per step. Unexpected outcomes stop the demo. `make down` removes the disposable lab.

## Untested integrations

Entra Conditional Access, ID Protection, Azure Container Apps, Okta Adaptive MFA.

IAM 2027 · Trends 1, 4, 6, 7 · [Apache-2.0](LICENSE)
