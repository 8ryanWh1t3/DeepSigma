# Deep Sigma

**Deep Sigma helps teams check why a decision was made, who had authority to act and whether the action worked.** It connects the original claim, the rules that applied and the evidence of the outcome.

A museum operator marks a catalog problem fixed. A week later, a curator asks, **“Who checked?”** Deep Sigma replays the decision so the curator can find the observation that confirmed the fix or see that it is missing.

This repository uses fictional examples. The replay can flag a case for review. It cannot approve or apply a change.

## Read the replay

In [one catalog correction](docs/evidence.md#what-closes-the-catalog-case), a reviewer approves the fix at hour 4, an operator applies it at hour 5, and an auditor checks the result at hour 6. The record ends with a lesson at hour 7.

The demo runs three versions of that story.

| Result | What the reviewer learns |
|---|---|
| **CLOSED** | An independent observation confirms the fix. The history includes a lesson. |
| **HOLD** | All eight records are present, but the observation is missing. The team still needs evidence. |
| **REVIEW** | The evidence changed first, then the goal. The reviewer can see both changes even after the patch reversed them. |

## Run the example

**[Starter distribution is paused](starter/README.md).** Windows flagged the earlier ZIP. Do not download or run that archive. The commands below use the source checkout.

From the repository root, use a fresh Python 3.11+ virtual environment.

```sh
python -m pip install rdflib==7.6.0
python -m public_demo
```

Expect **CLOSED**, **HOLD** and **REVIEW**, in that order. To inspect the evidence behind each result, run `python -m public_demo --json`.

## Follow one decision

**Activity** records what happened. **Structure** identifies the decision and who held each role. **Governance** uses Python rules called **Physics** to check whether each person had authority when they acted.

```mermaid
flowchart TD
    A["Activity · CERPA JSON"] --> P["Physics · Python checks"]
    S["Structure · World model TTL"] --> P
    P --> H["HOLD · Evidence gap"]
    P --> R["REVIEW · Drift"]
    P --> C["CLOSED · Verified"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,S input
    class P check
    class H,R flag
    class C pass
    linkStyle default stroke:#436752,stroke-width:2px
```

| I want to… | Start here |
|---|---|
| Trace a result back to the rules | [How the three layers work](docs/decision-replay.md) |
| Find another example or a component | [Repository map](docs/README.md) |
| Understand what has been implemented and tested | [Public design status](docs/design-status.md) |

## Verify a checkout

<details>
<summary>Full checks for contributors</summary>

Use Python 3.11+ and Node.js 22+ from the repository root.

```sh
python -m pip install -r tools/requirements-test.txt
python tools/component_catalog.py check
python tools/diagrams.py check
python tools/public_sync.py check
python tools/verify.py
```

[GitHub Actions](.github/workflows/verify.yml) checks [five packages against both source and installed wheels](docs/build-checks.md) and runs the Linux filesystem cases. Follow the [sync checklist](PUBLIC_SYNC.md) when changing a component. The [component notices](docs/README.md#component-notices) describe the different terms that apply across this repository.

</details>
