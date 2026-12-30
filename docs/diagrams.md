# Diagram guide

[Home](../README.md) · [Component catalog](components.md) · [Design status](design-status.md)

Start with the decision. Follow its evidence to the result, then check how the software earned its verification status.

Looking for illustrations? The [teaching graphics gallery](workbook-graphics.md) and [image archive](images/README.md) are illustrative references, separate from the reviewed Mermaid diagrams.

| Question | Diagram | Evidence |
|---|---|---|
| What joins the event history to the world model? | [The three layers](../README.md#follow-one-decision) | [Replay](../public_demo/replay.py) |
| Can a former owner verify a correction? | [Claim through lesson](evidence.md#what-closes-the-catalog-case) | [Grant](../public_demo/world.ttl), [record](../public_demo/episode.json) and [ownership tests](../tests/test_advisory.py) |
| What makes a case stay open? | [HOLD, REVIEW or CLOSED](decision-replay.md#what-decides-the-result) | [Decision tests](../tests/test_reconciliation.py) |
| Why can a restored state still need review? | [Cumulative drift](decision-replay.md#why-a-return-to-baseline-still-matters) | [Advisory tests](../tests/test_advisory.py) |
| Can a workflow save labor and still miss the cutoff? | [Paired timing checks](paired-checks.md#did-both-workflows-meet-the-limits) | [Timing and hold tests](../tests/test_paired_checks.py) |
| Who may review the loan? | [Scope and authority](feasibility.md#does-the-grant-cover-the-request) | [Intake checks](../public_demo/feasibility.py) |
| Can a copy count as a second source? | [Independent findings](feasibility.md#are-the-findings-independent) | [Evidence tests](../tests/test_feasibility.py) |
| What if the grant ends as the review finishes? | [Review window](feasibility.md#will-the-full-review-fit) | [Timing tests](../tests/test_feasibility.py) |
| Which report stays active? | [Source correction](loan-corrections.md#who-can-correct-the-finding) | [Revision history](../public_demo/loan_corrections.py) |
| Can six free minutes accommodate four minutes of work? | [Protected review time](loan-corrections.md#does-the-calendar-have-enough-room) | [Calendar tests](../tests/test_loan_corrections.py) |
| Can the curator use a receipt after evidence changes? | [Final review](loan-corrections.md#what-makes-the-receipt-count) | [Receipt tests](../tests/test_loan_corrections.py) |
| Can a later report repair an earlier screen? | [Before intake](loan-intake.md#which-reports-count-before-intake) | [Screening rules](../public_demo/loan_intake.py) |
| Who gets the last opening? | [Shared calendar](loan-intake.md#which-request-gets-the-last-opening) | [Booking tests](../tests/test_loan_intake.py) |
| Why track work that stays on hold? | [Staff budget](loan-intake.md#where-do-the-staff-minutes-go) | [Workload tests](../tests/test_loan_intake.py) |
| Can the lamp go first? | [Competing deadlines](loan-queue.md#can-the-lamp-go-first) | [Museum queue](../public_demo/loan_queue.py) |
| Which openings protect the whole group? | [Last feasible start](loan-queue.md#when-must-the-first-review-start) | [Independent search](../tests/test_loan_queue.py) |
| What if authority changes during review? | [Check both boundaries](loan-queue.md#does-the-reservation-still-count) | [Replay tests](../tests/test_loan_queue.py) |
| Does an old acceptance cover a corrected report? | [Bowl report](loan-handoff.md#which-report-did-ari-accept) | [Acceptance checks](../public_demo/loan_handoff.py) |
| Can both calendars fit while the budget fails? | [Parallel reviews](loan-handoff.md#can-the-curators-share-the-work) | [Handoff tests](../tests/test_loan_handoff.py) |
| Does one revocation invalidate the other review? | [Exhibition handoff](loan-handoff.md#what-happens-when-the-grant-ends) | [Receipt checks](../tests/test_loan_handoff.py) |
| Can an old confirmation clear a new report? | [The lab objection](loan-sources.md#which-source-can-clear-the-objection) | [Source journal](../public_demo/loan_sources.py) |
| Did two senders rely on the same record? | [Independent support](loan-sources.md#are-the-confirmations-independent) | [Confirmation tests](../tests/test_loan_sources.py) |
| Can the staff budget fit while the desk falls behind? | [Preparation deadline](loan-sources.md#when-does-the-desk-run-out-of-time) | [Desk timing tests](../tests/test_loan_sources.py) |
| Can the lab reopen a held request? | [The second screen](loan-windows.md#what-changed-after-the-first-hold) | [Corrected bowl report](../public_demo/loan_windows.py) |
| Why can four free minutes be too short? | [Ari's last opening](loan-windows.md#where-is-the-last-uninterrupted-opening) | [Calendar tests](../tests/test_loan_windows.py) |
| Should two shortfalls be added? | [Separate escalations](loan-windows.md#who-needs-to-act-on-a-shortfall) | [Shortfall tests](../tests/test_loan_windows.py) |
| Which lab report belongs in the comparison? | [Before intake](loan-pair.md#what-must-the-lab-correct-before-intake) | [Confirmation tests](../tests/test_loan_pair.py) |
| Why do three four-minute openings fail? | [Two curators and one lamp](loan-pair.md#when-are-all-three-calendars-free) | [Joint opening](../public_demo/loan_pair.py) |
| Will another funded minute help? | [Separate shortages](loan-pair.md#which-shortage-needs-attention) | [Escalation tests](../tests/test_loan_pair.py) |
| Do the notes describe the same feature? | [One question](loan-reading.md#which-notes-answer-the-same-question) | [Shared terminology](../public_demo/loan_reading.py) |
| Are two reports based on the same photo? | [Original observations](loan-reading.md#do-two-reports-provide-independent-support) | [Independence tests](../tests/test_loan_reading.py) |
| Can a canceled request still reveal a disagreement? | [Courier at noon](loan-reading.md#what-if-the-courier-replies-at-noon) | [Cutoff tests](../tests/test_loan_reading.py) |
| Did both observations arrive in time? | [Before submission](loan-preflight.md#which-notes-arrived-before-submission) | [Early readings](../public_demo/loan_preflight.py) |
| When did the curator learn of a revocation? | [Grant coverage](loan-preflight.md#how-long-must-authority-last) | [Timing tests](../tests/test_loan_preflight.py) |
| Is Ari free for stock as well as the joint review? | [Stock check](loan-preflight.md#where-does-the-stock-check-fit) | [Calendar search](../tests/test_loan_preflight.py) |
| When is a score withheld? | [Eight dimensions](coherence.md#when-can-we-report-a-coherence-index) | [Scoring rules](../public_demo/ci8.py) |
| Can a candidate advance with the same score after a source changes? | [Evidence and promotion](build-checks.md#when-does-a-score-need-refreshing) | [Scoring tests](../pyAltCog/tests/test_scoring.py) |
| Can two terms with the same label be reused? | [Concept review](build-checks.md#when-can-a-term-be-reused) | [Vocabulary tests](../pyONTOLOGY/tests/test_pyontology.py) |
| Did the search exhaust the map or hit its limit? | [Cartography routes](build-checks.md#what-does-a-missing-route-mean) | [Direction and depth tests](../tests/test_cartography.py) |
| Which tests use another distribution? | [Verification dependencies](#what-the-test-runner-proves) | [Test runner](../tools/verify.py) |
| What evidence would let VINCULUM advance? | [Candidate review](evidence.md#what-would-lock-vinculum-082) | [Acceptance standard](../v82_ACCEPTANCE.md) |
| How does an approved change reach main? | [Publication process](../PUBLIC_SYNC.md#how-an-update-reaches-main) | [Verification workflow](../.github/workflows/verify.yml) |

## What the test runner proves

[Six packages](build-checks.md) each run their suite against source and an installed wheel. The [runner](../tools/verify.py) rebuilds Core first. Cartography uses the corresponding Core copy for its [adapter checks](../pyCART_v0_1_0/tests/test_native_optional.py). The arrows show dependencies. The suites run in sequence and stop on failure.

```mermaid
flowchart TD
    W["Core base, source and data"] --> S["Run package source tests"]
    W -->|Matching Core copy| D["Cartography"]
    D --> S
    R["Four other source packages"] --> S
    S --> I{"Wheel matches source and version?"}
    I -->|No| X["Stop and investigate"]
    I -->|Yes| T["Verify import and repeat tests"]
    F["Folding add-on"] --> P["Test the pipeline handoff"]
    V["VINCULUM 0.7.0 host"] --> P
    T --> A{"All selected checks pass?"}
    P --> A
    O["Other suites and demos"] --> A
    A -->|No| X
    A -->|Yes| Y["Verified checkout"]

    classDef input fill:#B6BFC1,stroke:#644B1E,color:#644B1E
    classDef check fill:#644B1E,stroke:#B6BFC1,color:#FFEFAE
    classDef flag fill:#FFEFAE,stroke:#EB5324,stroke-width:3px,color:#644B1E
    classDef pass fill:#FFEFAE,stroke:#644B1E,color:#644B1E
    class W,D,R,F,V,O input
    class A,I check
    class X flag
    class S,T,P,Y pass
    linkStyle default stroke:#97ACC8,stroke-width:2px
```

The [Folding test](../VINCULUM_FOLDING_ADDON_v0.1.0/tests/test_host_integration.py) checks one handoff with the 0.7.0 host. It leaves the full host suite outside this run. Review the [catalog](components.md) for the scope of other checks. A green result does not promote a release candidate or lift a distribution hold.

## Keep the drawings current

1. Run `python tools/diagrams.py check`. It lists diagrams affected by changes to their source, fixtures, tests or diagram text. The [dependency list](../tools/diagrams.py) identifies what each drawing depends on.
2. Compare each affected drawing with the changed behavior. Revise its labels, branches and evidence links where needed. Give each new diagram its own heading, add it to the table above and register its evidence.
3. Record the reviewed diagram with `python tools/diagrams.py review ID` using the ID from the check. Inspect the change in [diagram reviews](diagram-reviews.json). Repeat for each affected diagram, then follow the [public checklist](../PUBLIC_SYNC.md#change-checklist).
4. Check the rendered diagrams on GitHub before merging. Automation parses Mermaid and flags changes. A person still needs to check meaning and readability.
