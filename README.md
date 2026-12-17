![Lindevoort · Dynamic authorization](assets/cover.en.svg)

# Can the assistant still save a note?

[Nederlands](README.nl.md) · [All demos](https://github.com/oomny-nl/identity-2027)

A caseworker and an assistant open the same case. The device needs review before the assistant can save a note. Count the writes after the review and after offboarding.

[Watch the caseworker demo · 64 s](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-dynamic.en.mp4) · [Read the transcript](https://github.com/oomny-nl/identity-2027/blob/main/walkthroughs/identity-dynamic.en.json)

![Local outcomes in order · identity-dynamic](walkthrough.en.gif)

## Try the case desk

Run `make desk`, then open the [local case](http://127.0.0.1:8787/).
Open C-17 and assign the assistant. Raise the risk and click **Save note**.
The counter stays at zero. Confirm the review and try again. One note appears.
End employment and retry. The counter stays at one.

All tabs share one fictional desk. Use it on your own machine only. The buttons simulate
staff changes and device signals. Each read or write calls the actual local MCP tool and
case API. The video shows eight actions with pauses for reading. The log shows the
three latest decisions. Press Ctrl+C and run `make down` to stop.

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

The local run passed 9 tests and produced these decisions.

```text
01  ALLOW  The caseworker opens the assigned case.
02  ALLOW  The agent reads the same case.
03  DENY   Another case is out of scope.
04  DENY   Device risk changed. Reassess before writing.
05  ALLOW  Reassessment complete. One note saved.
06  DENY   The owner left. The agent has to stop.
```

Use `FORMAT=json make demo` for one JSON record per step. Unexpected outcomes stop the demo. `make down` removes the disposable lab.

## What did Microsoft Entra show?

Conditional Access **What If** matched the report-only policy at high risk.
It skipped the policy at low and medium risk. On 16 December 2026, both
Identity Protection queries (`riskyUsers` and `riskDetections`) returned HTTP 200.

## What did Okta enforce?

Okta classified both sign-ins as high risk. With the app rule set to Low,
the catch-all rule allowed access. With the rule set to High, Okta challenged
the user and verified a passkey. The client verified the signed ID token and MFA claim.

The blocked write above runs locally. A risk change during an active cloud session
and enforcement in Azure Container Apps remain untested.

[See the measurements and limitations](https://github.com/oomny-nl/identity-2027/blob/main/PLATFORMS.md)

IAM 2027 · Trends 1, 4, 6, 7 · [Apache-2.0](LICENSE)
