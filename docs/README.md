# Repository map

**New here?** [Follow the catalog correction](../README.md#read-the-replay) or [run the three outcomes](../README.md#run-the-example). You can read the other examples in any order.

## Begin with a question

| What do you want to understand? | Read first | Inspect next |
|---|---|---|
| Can I try the checks without Python? | [EDGE gallery](../public_demo/edge/README.md) | [Browser checks](../tests/test_edge.py) |
| Why did one decision close? | [Evidence and authority](evidence.md#what-closes-the-catalog-case) | [Event history](../public_demo/episode.json) and [roles](../public_demo/world.ttl) |
| Why does a restored value still trigger review? | [Decision replay](decision-replay.md#why-a-return-to-baseline-still-matters) | [Drift checks](../tests/test_advisory.py) |
| How does the design fit together? | [Three layers](decision-replay.md) | [Diagram guide](diagrams.md) |
| Where are the illustrated teaching concepts? | [Graphics gallery](workbook-graphics.md) | [Image archive](images/README.md) |
| How do we measure a group of decisions? | [Coherence Index (CI8)](coherence.md) | Add `ci8` to the last [demo command](../README.md#run-the-example). |
| Can a faster workflow still miss a deadline? | [Compare the same two requests](paired-checks.md) | [Museum loan examples](#museum-loan-examples) |
| Which version should I use? | [Active components](components.md#active) | [Build checks](build-checks.md) and [earlier versions](../archive/README.md) |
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

## Choose a component

Start with the [active catalog](components.md#active) for current source versions and links. The [decision replay](../README.md#run-the-example) runs on its own. You can try it without installing the component libraries.

| Task | Where to start |
|---|---|
| Compare explanations or decision histories | [pyAltCog](../pyAltCog/) and [pyCONTRAST](../pyCONTRAST/) |
| Trace the impact of a changed report | [Cartography route checks](build-checks.md#what-does-a-missing-route-mean) |
| Trace work to decisions or reconcile vocabulary | [pyDOGE](../pyDOGE/) and [pyONTOLOGY](../pyONTOLOGY/) |
| Rebuild Core and exercise the policy bridge | [Core with OpenShell](../OPENSHELL/) |
| Inspect graphs or simulate choices in a browser | [Workbench](../public_demo/edge/workbench.html) and [NAT LAB](../public_demo/edge/nat-lab.html) |

For the browser examples, open a local copy of the HTML file. The [demo checks](../tests/demo_checks.cjs) cover selected behavior. For the Python libraries, follow the setup instructions in each source folder.

## References and earlier versions

- **EDGE gallery.** [Four fictional museum demos](../public_demo/edge/README.md) cover authority, memory, independent verification and changes to evidence. These reference examples run locally.
- **Reference tools.** The [reference catalog](components.md#reference) includes the DOO 0.3 draft, Cartography, Folding, Liddell Lens and other prototypes.
- **VINCULUM.** The [0.8.2 candidate](components.md#candidate) awaits separate approval. The [Folding check](../VINCULUM_FOLDING_ADDON_v0.1.0/tests/test_host_integration.py) still uses the [0.7.0 host](components.md#required-inputs). The [VINCULUM artwork](images/collections/VINCULUM/) is a separate collection.
- **Earlier versions.** The [archive index](../archive/README.md) maps previous paths to preserved files and explains which source to use now.

## Where did the files go?

[Image archive](images/README.md) · [Earlier builds and experiments](../archive/README.md) · [Current diagrams](diagrams.md)

The **FIRST education pilot** pairs a [teaching playbook](education/Deep_Sigma_FIRST.docx) with a [workbook](education/Deep_Sigma_FIRST.xlsx). Both moved from the repository root to `docs/education/`. The demo needs neither file.

<details>
<summary>What belongs at the repository root?</summary>

| What you’re looking for | Where it lives and why |
|---|---|
| First example | [README](../README.md) explains the [runnable case](../public_demo/). [Documentation](README.md) holds guides and supporting materials. |
| Maintained software | The [active catalog](components.md#active) links five source builds and two browser examples alongside the replay. The runner checks them at their published paths. |
| Other tools | [References](components.md#reference) include the ontology draft, libraries, prototypes and browser tools. Keeping their paths preserves package discovery, setup instructions and tests. |
| Older code | [Archive](../archive/README.md) holds earlier versions. The [Folding host](../vinculum-pylib-v0.7.0/) stays at the root because a test imports it. |
| Release records | The candidate ZIP stays beside its [metadata](../v82_RELEASE.json), [validation](../v82_VALIDATION.md) and [acceptance criteria](../v82_ACCEPTANCE.md). The [starter](../starter/README.md) holds notices for a paused distribution. |
| Maintenance | The [catalog data](../components.json) and [inventory](../public-baseline.json) feed the [tools](../tools/), [tests](../tests/) and [GitHub workflow](../.github/workflows/verify.yml). [Public sync](../PUBLIC_SYNC.md) explains how to update them. |

</details>

## For maintainers

[Verify the checkout](../README.md#verify-a-checkout) before following the [public update checklist](../PUBLIC_SYNC.md#change-checklist). For evidence behind the example, see the [replay code](../public_demo/replay.py), [CI8 scorer](../public_demo/ci8.py) and [regression tests](../tests/test_reconciliation.py).

## Component notices

Check the terms for each component before reuse. The tree includes [MIT](../pyAltCog/LICENSE), [Apache 2.0](../pyCONTRAST/LICENSE) and [proprietary](../pyVSA/pyproject.toml) notices. VINCULUM defines its scope in the [candidate notes](../v82_VALIDATION.md). No repository-wide license is implied.
