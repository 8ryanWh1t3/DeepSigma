# Repository map

**New here?** [Follow the catalog correction](../README.md#read-the-replay) or [run the three outcomes](../README.md#run-the-example). You can read the other examples in any order.

## Begin with a question

| What do you want to understand? | Read first | Inspect next |
|---|---|---|
| Why did one decision close? | [Evidence and authority](evidence.md#what-closes-the-catalog-case) | [Event history](../public_demo/episode.json) and [roles](../public_demo/world.ttl) |
| Why does a restored value still trigger review? | [Decision replay](decision-replay.md#why-a-return-to-baseline-still-matters) | [Drift checks](../tests/test_advisory.py) |
| How does the design fit together? | [Three layers](decision-replay.md) | [Diagram guide](diagrams.md) |
| How do we measure a group of decisions? | [Coherence Index (CI8)](coherence.md) | Run `python -m public_demo ci8` after the [example setup](../README.md#run-the-example). |
| Can a faster workflow still miss a deadline? | [Compare the same two requests](paired-checks.md) | [Museum loan examples](#museum-loan-examples) |
| Which components are current? | [Component catalog](components.md) | [Build checks](build-checks.md) and [component notices](#component-notices) |
| What is ready for use? | [Public design status](design-status.md) | [Starter status](../starter/README.md) and [release evidence](evidence.md) |

The catalog example follows **one decision**. CI8 uses a **separate group of synthetic measurements**. Its score cannot close the catalog case or authorize a change.

## Museum loan examples

<details>
<summary>Browse ten cases by question</summary>

### Evidence and objections

| Question | Where to look | What to inspect |
|---|---|---|
| Can a review finish while the grant is active? | [Museum loan](feasibility.md) | Scope, independent findings and a last-minute revocation |
| Can the curator still finish after a source corrects its report? | [Reopened loan](loan-corrections.md) | Source history, occupied time and a matching review receipt |
| Can a canceled request still reveal a crack? | [Syntopical reading](loan-reading.md) | A common question, independent observations and a disputed conclusion |

### Time and staff capacity

| Question | Where to look | What to inspect |
|---|---|---|
| Which loans can share a curator? | [Screen a batch](loan-intake.md) | Reports before intake, protected openings and staff minutes |
| Can one loan go first without displacing another? | [Protect the last feasible start](loan-queue.md) | Competing deadlines, fixed bookings and checks at the start and finish |
| Can the museum submit both loans by minute six? | [Source checks](loan-sources.md) | Independent confirmations, an earlier objection and time at one preparation desk |
| Can Ari finish the bowl review by noon? | [Last opening](loan-windows.md) | A corrected source, a fixed booking and separate calendar and staff limits |

### Shared reviews

| Question | Where to look | What to inspect |
|---|---|---|
| Can two curators complete one handoff? | [Exhibition loans](loan-handoff.md) | Accepted corrections, separate calendars and a shared staff budget |
| Can two glazes be compared under one lamp? | [Joint review](loan-pair.md) | One confirmed correction, three calendars and a shared staff budget |
| Can Ari save the last four minutes? | [Before submission](loan-preflight.md) | Early comparison, grant coverage and a flexible stock check |

</details>

## Decision components

The public demo runs independently. The [component catalog](components.md) lists verification scope and reuse terms. The [machine-readable catalog](../components.json) also lists dependencies and versions. Use each component’s own setup instructions.

| Task | Component | Public source |
|---|---|---|
| Test alternative explanations before promotion | [pyAltCog](../pyAltCog/) | 0.1.2 |
| Compare episodes and observed outcomes | [pyCONTRAST](../pyCONTRAST/) | 0.1.2 |
| Preserve snapshots of work and decisions | [pyDOGE](../pyDOGE/) | 0.1.1 |
| Reconcile terminology across vocabularies | [pyONTOLOGY](../pyONTOLOGY/) | 0.1.2 |
| Rebuild Core and exercise the policy bridge | [OpenShell](../OPENSHELL/) | 2.1.2+reconciled.2 |
| Define the vocabulary for decisions | [Decision Operations Ontology](../DOO_v0.3/) | [0.3 draft](../DOO_v0.3/CONFORMANCE.md) |
| Trace dependencies between decisions | [Cartography](../pyCART_v0_1_0/) | 0.1.0 |

## Browser demonstrations

Download a local copy of [Workbench](../WORKBENCH.html) to inspect graphs or [NAT LAB](../Deep_Sigma_NAT_LAB_SIM_v0_4_1.html) to simulate decisions. Open the HTML file in a browser. The [demo checks](../tests/demo_checks.cjs) document the supported query and state transitions.

## Other prototypes and references

| Area | Projects |
|---|---|
| Evidence and observations | [Voice semantics](../pyVSA/) · [Multimodal discovery](../pyOVIS_v0.1.0/) · [Pattern triage](../pyGreyZone/) |
| Coordination and measurement | [P2P C2](../P2PC2/) · [Liddell Lens](../WK38%20LIDDELL%20LENS/DEEP_SIGMA_Liddell_Lens_v1_0_0/) · [Zipf Compensator](../WK38_DEEP_SIGMA_ZIPF_COMPENSATOR/) |
| Earlier vocabulary | [DOO 0.2](../DOO/) · [Migration to 0.3](../DOO_v0.3/migration/) |

### VINCULUM versions

Start with the [0.8.2 candidate validation](../v82_VALIDATION.md), [acceptance criteria](../v82_ACCEPTANCE.md) and [release metadata](../v82_RELEASE.json). The [candidate archive](../v82_VINCULUM.zip) remains subject to separate release review.

Earlier work includes [0.4.0](../pyVinculum/), [0.5.0](../PyVinculum-v0.5.0/), [0.5.2](../pyVINCULUM-v0.5.2/), [0.7.0](../vinculum-pylib-v0.7.0/), the [runtime harness](../M/M_README.md) and the [folding add-on](../VINCULUM_FOLDING_ADDON_v0.1.0/). Use separate environments for distributions that share a Python import name. Historical wheels and reports describe the versions they shipped with.

## For maintainers

[Verify the checkout](../README.md#verify-a-checkout) before following the [public update checklist](../PUBLIC_SYNC.md#change-checklist). For evidence behind the example, see the [replay code](../public_demo/replay.py), [CI8 scorer](../public_demo/ci8.py) and [regression tests](../tests/test_reconciliation.py).

## Component notices

Check the terms for each component before reuse. The tree includes [MIT](../pyAltCog/LICENSE), [Apache 2.0](../pyCONTRAST/LICENSE) and [proprietary](../pyVSA/pyproject.toml) notices. VINCULUM defines its scope in the [candidate notes](../v82_VALIDATION.md). No repository-wide license is implied.
