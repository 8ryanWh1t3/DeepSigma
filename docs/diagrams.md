# Diagram guide

[Home](../README.md) · [Component catalog](components.md) · [Design status](design-status.md)

Start with the decision. Follow its evidence to the result, then check how the software earned its verification status.

| Question | Diagram | Evidence |
|---|---|---|
| What joins the event history to the world model? | [The three layers](../README.md#follow-one-decision) | [Replay](../public_demo/replay.py) |
| Who can approve a patch and who verifies it? | [Claim through lesson](evidence.md#what-closes-the-catalog-case) | [Grant](../public_demo/world.ttl) and [record](../public_demo/episode.json) |
| What makes a case stay open? | [HOLD, REVIEW or CLOSED](decision-replay.md#what-decides-the-result) | [Decision tests](../tests/test_reconciliation.py) |
| Why can a restored state still need review? | [Cumulative drift](decision-replay.md#why-a-return-to-baseline-still-matters) | [Advisory tests](../tests/test_advisory.py) |
| When is a score withheld? | [Eight dimensions](coherence.md#when-can-we-report-a-coherence-index) | [Scoring rules](../public_demo/ci8.py) |
| Which tests use another distribution? | [Verification dependencies](#what-the-test-runner-proves) | [Test runner](../tools/verify.py) |
| What evidence would let VINCULUM advance? | [Candidate review](evidence.md#what-would-lock-vinculum-082) | [Acceptance standard](../v82_ACCEPTANCE.md) |
| How does an approved change reach main? | [Publication process](../PUBLIC_SYNC.md#how-an-update-reaches-main) | [Verification workflow](../.github/workflows/verify.yml) |

## What the test runner proves

Two dependencies play different roles. Core supplies a base for rebuilding. The Folding tests import a host to check interoperability. The arrows show dependencies. The [runner](../tools/verify.py) executes the suites in sequence.

```mermaid
flowchart TD
    W["Core 2.1.2 wheel"] --> R["Rebuild with public source"]
    R --> S["Test source"]
    R --> I["Test installed wheel"]
    F["Folding add-on"] --> P["Test the pipeline handoff"]
    V["VINCULUM 0.7.0 host"] --> P
    S --> A{"All selected checks pass?"}
    I --> A
    P --> A
    O["Other package and demo tests"] --> A
    A -->|No| X["Investigate failures"]
    A -->|Yes| Y["Verified checkout"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class W,F,V,O input
    class A,R check
    class X flag
    class S,I,P,Y pass
    linkStyle default stroke:#436752,stroke-width:2px
```

OpenShell tests the source and the installed wheel from separate directories. The [Folding test](../VINCULUM_FOLDING_ADDON_v0.1.0/tests/test_host_integration.py) checks one handoff with the 0.7.0 host. It leaves the full host suite outside this run. Review the [catalog](components.md) for the scope of other checks. A green result does not promote a release candidate or lift a distribution hold.

## Keep the drawings current

1. Run `python tools/diagrams.py check`. It lists diagrams affected by changes to their source, fixtures, tests or diagram text. The [dependency list](../tools/diagrams.py) identifies what each drawing depends on.
2. Compare each affected drawing with the changed behavior. Revise its labels, branches and evidence links where needed. Give each new diagram its own heading, add it to the table above and register its evidence.
3. Record the reviewed diagram with `python tools/diagrams.py review ID` using the ID from the check. Inspect the change in [diagram reviews](diagram-reviews.json). Repeat for each affected diagram, then follow the [public checklist](../PUBLIC_SYNC.md#change-checklist).
4. Check the rendered diagrams on GitHub before merging. Automation parses Mermaid and flags changes. A person still needs to check meaning and readability.
