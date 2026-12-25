# Component catalog

[Home](../README.md) · [Repository map](README.md) · [Verification evidence](evidence.md)

**35 components.** [Active (8)](#active) · [Reference (16)](#reference) · [Candidate (1)](#candidate) · [Required inputs (2)](#required-inputs) · [Archive (8)](#archive)

Choose by role first. A passing check does not approve a release. The [decision replay](../README.md#run-the-example) works on its own.

## Active

Start here for maintained source and examples. For the Python libraries, use each source folder's setup instructions. The 0.1.0 wheels in the archive belong to earlier builds of pyAltCog, pyDOGE and pyONTOLOGY.

| Component | Version | Purpose | Layers | Checks | Rights |
|---|---|---|---|---|---|
| [Decision replay and CI8 examples](../public_demo) | unversioned | Replay a decision, check evidence and authority before booking museum reviews, or score eight organizational measures. | All three | Tested | [Unspecified](../starter/NOTICE.md) |
| [pyAltCog](../pyAltCog) | 0.1.2 | Compare competing explanations and recheck evidence before promoting a candidate. | Activity, Physics | Tested | [MIT](../pyAltCog/LICENSE) |
| [pyCONTRAST](../pyCONTRAST) | 0.1.2 | Compare decision episodes and form labeled examples from observed outcomes. | Activity, Physics | Tested | [Apache-2.0](../pyCONTRAST/LICENSE) |
| [pyDOGE](../pyDOGE) | 0.1.1 | Trace work to policies, owners and dependencies while preserving the evidence behind each decision. | All three | Tested | [MIT](../pyDOGE/LICENSE) |
| [pyONTOLOGY](../pyONTOLOGY) | 0.1.2 | Register vocabulary modules, detect ambiguous terms and propose mappings for review. | Structure, Physics | Tested | [MIT](../pyONTOLOGY/LICENSE) |
| [Deep Sigma Core with OpenShell](../OPENSHELL) | 2.1.2+reconciled.2 | Rebuild Core, check policy changes and compile mission contracts into OpenShell policies. | All three | Tested | [MIT](../OPENSHELL/LICENSE) |
| [Ontology Workbench](../WORKBENCH.html) | 0.10.0 | Inspect graphs, query relationships and check supported constraints in a browser. | Structure, Physics | Tested | Unspecified |
| [NAT LAB simulation](../Deep_Sigma_NAT_LAB_SIM_v0_4_1.html) | 0.4.1 | Explore competing explanations, correction choices and their effects on a simulated decision history. | Activity, Physics | Tested | Unspecified |

## Reference

Use these tools, prototypes and vocabularies for specific tasks. Test coverage and maintenance status are separate.

| Component | Version | Purpose | Layers | Checks | Rights |
|---|---|---|---|---|---|
| [Decision Operations Ontology](../DOO_v0.3) | 0.3 | Define decision records, authority, evidence and replay profiles in RDF and SHACL. | Structure, Physics | Manual | [Unspecified](../DOO_v0.3/README.md) |
| [Coherence Ops Core ontology](../pyONTOLOGY/examples/ontologies/coherence_ops_v2.ttl) | 2.0.0 | Model decisions, beliefs, narratives and the operational functions and events that connect them. | Structure | Tested | [CC-BY-4.0](../pyONTOLOGY/examples/ontologies/coherence_ops_v2.ttl) |
| [Coherence Ops six lenses](../pyONTOLOGY/examples/ontologies/coherence_ops_lenses_v2.1.ttl) | 2.1.0 | Extend the Core ontology with six perspectives on who performs work and why. | Structure | Tested | Unspecified |
| [P2P C2](../P2PC2) | 0.1.0 | Reconcile peer records and route conflicting observations into a review process. | All three | Tested | [Proprietary prototype](../P2PC2/pyproject.toml) |
| [Deep Sigma Cartography](../pyCART_v0_1_0) | 0.1.0 | Map evidence and decision dependencies to trace which records a change could affect. | Structure, Physics | Manual | [MIT](../pyCART_v0_1_0/LICENSE) |
| [Voice Semantic Adapter](../pyVSA) | 0.1.0 | Turn transcripts into candidate claims, events and graph relationships with source references. | Activity, Structure | Manual | [Proprietary - Deep Sigma](../pyVSA/pyproject.toml) |
| [pyOVIS](../pyOVIS_v0.1.0) | 0.1.0 | Index multimodal material and find candidate relationships for review. | Structure, Physics | Manual | [Apache-2.0](../pyOVIS_v0.1.0/LICENSE) |
| [Gray Zone](../pyGreyZone) | 0.1.0 | Compare observations across channels, preserve source lineage and surface alternative explanations. | All three | Manual | [MIT](../pyGreyZone/LICENSE) |
| [Liddell Lens](../WK38%20LIDDELL%20LENS/DEEP_SIGMA_Liddell_Lens_v1_0_0) | 1.0.0 | Compare effort and elapsed time across paired workflows, including preparation and review. | Activity, Physics | Tested | Unspecified |
| [Zipf Compensator](../WK38_DEEP_SIGMA_ZIPF_COMPENSATOR) | 1.0.0 | Compare review priorities before and after a bounded adjustment for rare evidence. | Activity, Physics | Manual | Unspecified |
| [Policy Fence](../public_demo/edge/policy-fence.html) | 1.0.0 | Compare a draft with the source and check who can approve the exact version. | All three | Tested | Unspecified |
| [Decision Memory Register](../public_demo/edge/decision-memory.html) | 1.0.0 | Trace the original rationale, evidence and lesson after a museum decision changes. | All three | Tested | Unspecified |
| [Coherence Operations](../public_demo/edge/coherence-ops.html) | 1.0.0 | Replay a correction and test how authority, inspection and a retained lesson affect closure. | All three | Tested | Unspecified |
| [Genesis EDGE](../Deep_Sigma_Genesis_Demonstration_EDGE_v1_0_0_RC7_1.html) | 1.0.0 RC8 | Test a lab restriction, independent observation and lesson. Revised evidence reopens verification. | All three | Tested | Unspecified |
| [MP Action Doctrine Runtime Canvas](../MP_Action_Doctrine_Runtime_Canvas_v0_9_0_38.html) | 0.9.0 RC38 | Inspect synthetic doctrine objects and their relationships on an interactive canvas. | Activity, Structure | Unverified | Unspecified |
| [VINCULUM Folding](../VINCULUM_FOLDING_ADDON_v0.1.0) | 0.1.0 | Summarize an episode while retaining the evidence needed to reconstruct each finding. | All three | Tested | [Unspecified](../VINCULUM_FOLDING_ADDON_v0.1.0/NOTICE.md) |

## Candidate

Release approval is pending. Read the [acceptance criteria](../v82_ACCEPTANCE.md) and [validation report](../v82_VALIDATION.md) before evaluation.

| Component | Version | Purpose | Layers | Checks | Rights |
|---|---|---|---|---|---|
| [VINCULUM pyLib](../v82_VINCULUM.zip) | 0.8.2 | Evaluate model review, human approval and observed outcomes under separate closure rules. | All three | Unverified | [All rights reserved](../v82_VALIDATION.md) |

## Required inputs

Keep these historical versions in place. The Core build reads the base wheel. The Folding test imports the host for one handoff.

| Component | Version | Purpose | Layers | Checks | Rights |
|---|---|---|---|---|---|
| [Deep Sigma Core base](../OPENSHELL/dist/deepsigma-2.1.2-py3-none-any.whl) | 2.1.2 | Supply the pinned package files used to rebuild the OpenShell integration. | All three | Dependency | [MIT](../OPENSHELL/LICENSE) |
| [VINCULUM pyLib](../vinculum-pylib-v0.7.0) | 0.7.0 | Pair language and numeric representations and report agreement, conflict and uncertainty. | Structure, Physics | Dependency | Unspecified |

## Archive

See the [archive index](../archive/README.md) for former locations and current alternatives. Compare pyLib versions in separate environments because they share the same import name.

| Component | Version | Purpose | Layers | Checks | Rights |
|---|---|---|---|---|---|
| [Decision Operations Ontology](../archive/DOO-0.2) | 0.2 | Preserve the earlier modular decision vocabulary and its original constraints. | Structure, Physics | Unverified | [Unspecified](../archive/DOO-0.2/README.md) |
| [pyAltCog wheel](../archive/pyAltCog-0.1.0/dist/pyaltcog-0.1.0-py3-none-any.whl) | 0.1.0 | Preserve the earlier alternative explanation engine for comparison. | Activity, Physics | Unverified | [MIT](../pyAltCog/LICENSE) |
| [pyDOGE wheel](../archive/pyDOGE-0.1.0/dist/deep_sigma_pydoge-0.1.0-py3-none-any.whl) | 0.1.0 | Preserve the earlier work and decision diagnostics for comparison. | All three | Unverified | [MIT](../pyDOGE/LICENSE) |
| [pyONTOLOGY wheel](../archive/pyONTOLOGY-0.1.0/dist/deep_sigma_pyontology-0.1.0-py3-none-any.whl) | 0.1.0 | Preserve the earlier cross-vocabulary matching implementation for comparison. | Structure, Physics | Unverified | [MIT](../pyONTOLOGY/LICENSE) |
| [VINCULUM pyLib](../archive/vinculum-pylib-0.5.2) | 0.5.2 | Compare language and numerical claims while accounting for uncertainty on both sides. | Structure, Physics | Unverified | Unspecified |
| [VINCULUM pyLib](../archive/vinculum-pylib-0.5.0) | 0.5.0 | Measure the tension between probabilistic interpretations and deterministic constraints. | Structure, Physics | Unverified | Unspecified |
| [VINCULUM pyLib](../archive/vinculum-pylib-0.4.0) | 0.4.0 | Check historical governance records and the handoff from composition to decision review. | Activity, Physics | Manual | Unspecified |
| [VINCULUM Runtime](../archive/vinculum-runtime-0.5.0) | 0.5.0 | Connect model adapters, context limits and human escalation in the consolidated runtime harness. | Activity, Physics | Unverified | Unspecified |

## Reading the checks

- **Tested (17)** — The repository runner exercises selected behavior.
- **Dependency (2)** — The runner uses this input while checking another component.
- **Manual (7)** — A separate command is documented. Follow the component setup instructions first.
- **Unverified (9)** — The repository runner provides no behavioral check for this entry.

See the [three layers](decision-replay.md) for the architecture. Each component has its own terms. An unspecified license leaves reuse rights unresolved.

Generated from [components.json](../components.json), which lists commands, prerequisites and notes. After editing the data, run `python tools/component_catalog.py refresh`.
