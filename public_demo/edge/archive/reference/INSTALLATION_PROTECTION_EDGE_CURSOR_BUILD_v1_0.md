# Cursor Build Script — Installation Protection EDGE Walkthrough

Paste this entire file into Cursor Agent. It is an implementation prompt, not a shell script. Build the deliverables; do not stop at a plan.

## Assignment

Create `DEEP_SIGMA_INSTALLATION_PROTECTION_EDGE_v1_0.html`: a polished, fully working, offline, single-file HTML demonstration for an Army installation commander. The primary experience is a guided walkthrough that turns commander's intent and protection guidance into traceable decisions and verified corrective action. Also create `INSTALLATION_PROTECTION_EDGE_QA.md` recording actual checks, results, and limitations.

The user references an earlier national lab walkthrough. Its exact artifact was not recovered for this prompt. Do not claim this is an exact port. If an explicitly identified national lab reference is available in the Cursor workspace, inspect it and reuse its guided-tour interaction and visual conventions where compatible with this specification. Otherwise implement the complete walkthrough defined here without blocking.

Use the attached installation protection draft, reproduced below, as source material. Treat its 13 named functions as a source-defined demonstration catalog, not a verified official doctrinal enumeration. Do not silently replace, add, or merge functions. C-UAS is a cross-cutting coordination view and is not counted as function 14. All demo people, organizations, events, authorities, evidence, times, and performance targets are fictional. No connection to live installation systems is required.

Product title: `Installation Protection — Commander's Walkthrough`.
Brand: `DEEP SIGMA EDGE`.
Core question: `What protection requirements can we demonstrate today, and which shortfalls require the commander's decision?`
Visible banner: `DEMONSTRATION • SYNTHETIC DATA`.

## Outcome and implementation boundaries

Deliver one HTML file containing all CSS, JavaScript, inline SVG, configuration, source excerpts, and seed data. It must open directly through file:// in Microsoft Edge and Chrome and remain usable offline. No CDN, external fonts, fetch calls, APIs, telemetry, backend, installation, login, runtime package manager, or build step. Do not deploy or publish it. Development tools may be used for validation, but final HTML must have no runtime dependencies.

Implement native HTML/CSS/JavaScript. Use a small explicit state model and deterministic rules. Do not add a fake chatbot, simulated AI confidence, opaque coherence score, or pretend live feed. All narration is authored text. Determinism means the same demo inputs, rules, and simulated time produce the same results; it does not mean a predicted real-world outcome is certain.

First paint must show useful content immediately. Include visible static fallback text, a noscript message, and an initialization-error panel. Guard optional storage operations so disabled localStorage cannot produce a blank page. Escape imported/user-entered values with textContent or equivalent safe rendering. Do not use eval or executable imported HTML.

Read applicable workspace instructions. Preserve unrelated files. Finish the implementation and meaningful verification without asking routine design questions.

## Source treatment

Assign the provided draft `SRC-001`, with source status `DRAFT — DOCTRINE NOT VERIFIED`. Preserve its language in a Source drawer. Give every seeded protection requirement a source paragraph/excerpt and separately label the locally authored measurable demo acceptance criterion. A draft directive, a verified observation, and an approved decision are distinct objects.

The source's hyperlinks are unverified references. Do not promote them into authoritative current citations or invent paragraph numbers. Keep source-verification status separate from operational demonstration status; a successful exercise does not validate the draft's doctrine. Any future official baseline replacement must be an explicit versioned configuration change.

## Presentation design

Use a modern Army briefing aesthetic: deep charcoal #17201B, Army green #42563D, light warm background #F4F2E9, muted gold #B9A369, white panels, dark readable text. Reserve amber/red for actual demo exceptions. Use status labels and icons in addition to color. System fonts; body text at least 16px, presenter narration 20px or larger. Avoid camouflage textures, neon effects, official seals, invented classification markings, decorative radar animations, and dense technical vocabulary in the main flow.

Optimize for a 1440x900 briefing screen, with responsive use at 1024x768 and 390px wide. At narrow widths, drawers and compare panes stack. No clipped controls or full-page horizontal scrolling. Native focus indicators, keyboard navigation, readable contrast, aria labels, and reduced-motion support are required.

Persistent header: title, synthetic-data banner, simulated time, Start/Resume Walkthrough, Presenter Mode, Reset Demo, Export, Import. Primary tabs: Command Brief, Protection Functions, Dependencies, CERPA Cases, Decision Memory. A source/info drawer provides the longer explanations without cluttering the brief.

Command Brief shows four derived counts: requirements demonstrated, requirements needing review, open commander decisions, corrections awaiting verification. Counts must link to their underlying records. Always distinguish requirement counts from affected function counts and cases. Show a short mission statement and the next decision. No hardcoded dashboard statistics.

Presenter Mode makes the current scene, key question, visible action, result, and speaker notes dominant. Back/Next controls and scene progress remain available. An optional short automatic presentation may advance read-only scenes, but must pause for decision actions. Default to manual advancement.

## Guided walkthrough — nine scenes, approximately eight minutes

Each scene has an explicit title, target record/view, narrator text, audience question, and one main action. Next remains available for navigation but does not silently perform a required decision. Scene revisits are idempotent. Back changes presentation position, not the audit history. Reset is the only way to restore the original seed, and requires a clear local confirmation if edits exist.

### 1 — The commander's intent

Show the draft purpose, key tasks, end state, and seven priorities in readable form. Highlight life safety, mission continuity, accountable ownership, and demonstrated readiness.
Narration: "The commander's intent establishes what must remain possible. Every protection requirement needs an owner and evidence."
Action: `Open protection baseline`.
Question: "What must the installation continue to do under disruption?"

### 2 — Thirteen functions, one installation mission

Show all 13 source-listed functions, each with its guidance, lead role, supported mission, requirement, evidence, and status. C-UAS appears as a linked cross-cutting view. The source-status badge stays visible.
Narration: "The responsibilities are distributed. The mission depends on them working together."
Action: `Trace emergency notification`.
Question: "Which functions depend on the same notification path?"

### 3 — Follow the dependency

Show a small interactive dependency view with semantic edge labels, no real map or location. Path: mission continuity depends on emergency coordination; emergency coordination depends on a current notification roster; several functions use that roster. Clicking nodes opens real details and connected evidence. Provide an equivalent relationship table for accessibility.
Narration: "A shared dependency can affect several functions even when their individual plans appear complete."
Action: `Open baseline evidence`.
Question: "What evidence makes this requirement demonstrable?"

### 4 — The exercise exposes a gap

Inject one fixed synthetic tabletop event: a simulated UAS observation is reported through a test channel, and the exercise notification does not reach two designated coordination roles because the shared roster is stale. Do not treat the report as proof of hostile intent. There is no active attack or real response tasking.
Narration: "The exercise challenges a specific requirement: the coordination roster must reach every designated role."
Action: `Inject exercise finding`.
Create exactly one Event and one linked CERPA case. Show expected versus observed: 4 of 4 test roles acknowledged in the prior baseline; 2 of 4 in this exercise. Each acknowledgment is an evidence record. Mark the prior evidence superseded for current assessment without deleting it. Repeated injection is a no-op with a helpful explanation.
Question: "What changed, and what can we no longer demonstrate?"

### 5 — Review the consequences

Highlight the bounded dependency impact, and separate direct failed requirements from indirectly affected functions. Show risk to mission and risk to force as distinct qualitative, explicitly illustrative assessments. Review compares current drift/inaction, proposed intervention, and expected residual risk; no invented numeric risk arithmetic.
Narration: "The finding identifies a coordination gap. The review establishes its consequences, uncertainty, and decision owner."
Action: `Complete review` with named demo reviewer and rationale.
Question: "Who can approve this correction, and what evidence is still missing?"
Use a review conclusion limited to the roster and rehearsal scope. Do not infer C-UAS mitigation authority.

### 6 — Compare the proposed correction

Show Baseline A and Proposed B side by side: source version, roster version, two outdated role-contact placeholders, test scope, owner, expected effect, dependencies, and limitations. Contact values are fictional role identifiers, not personal contact information.
Narration: "The proposed change is visible before approval. We can inspect exactly what changes and what must be retested."
Action: `Stage correction`.
Patch: update the two fictional roster endpoints, assign an owner, and require a repeat acknowledgment exercise. Preserve the original version. Show an illustrative tradeoff: rehearsal consumes staff time and requires coordination; it does not prove every protection function is ready.
Question: "Does this correction address the finding without exceeding the approved scope?"

### 7 — Make the decision

Show the decision packet with reviewer, evidence, requested approver role, scoped demo authority, before/after diff, residual uncertainty, and required verification. The presenter selects the fictional commander role and explicitly records approval rationale.
Narration: "The system prepares the decision. The commander retains judgment and authority."
Action: `Approve demo correction`. Also offer Return for revision and Reject with reasons. Missing review, evidence, rationale, owner, or current patch version blocks approval. A role selector is only a demonstration identity; label it accordingly in the dialog.
Question: "What am I approving, and under what conditions?"
Approval does not apply changes. Neither approval nor Apply may create a real tasking, message, policy authorization, or operational response.

### 8 — Apply, then prove it worked

Action one: `Apply approved correction`, which updates only the approved roster version and marks the case `APPLIED — VERIFICATION PENDING`. Show that the unresolved requirement has not turned green.
Action two: `Run verification exercise`, which produces four new synthetic acknowledgments and verifies the same acceptance criterion against the new roster version. Show 4/4 only when those evidence records exist. Then mark this requirement demonstrated in the current demo scope, and mark the case Verified.
Narration: "Completion is a change. Closure requires evidence that the change worked."
Question: "What proves this correction was effective?"
Allow an optional failed-verification outcome. A failed retest keeps the case open, records the failure, and returns it for review; it never forces a green result.

### 9 — Retain the reason

Show one linked Claim → Event → Review → Patch → Apply chain, approval, verification, before/after values, owner, and remaining limitations. Export the decision packet and provide a print-friendly commander summary.
Narration: "The next commander can see the requirement, the finding, the decision, the correction, and the evidence."
Action: `Export decision packet`.
Question: "Can someone reconstruct why this decision was made?"
Final message: "Intent becomes accountable action. Evidence makes the result reviewable."
Offer Replay from baseline and Explore freely.

## Required protection catalog

Seed exactly the following source-listed functions. Proposed lead roles and measurable demo criteria below are illustrative configuration, not official assignments or Army standards. Preserve complete source guidance in each detail view.

| ID | Function | Demo lead | One measurable demo requirement |
|---|---|---|---|
| PF-01 | Antiterrorism | AT program lead | Scheduled exercise review has an owner and dated review evidence. |
| PF-02 | Physical security | Physical security lead | All three fictional test inspection records contain results and owners. |
| PF-03 | Law enforcement | Law enforcement lead | Designated coordination role acknowledges the exercise notification. |
| PF-04 | Operations security | OPSEC lead | Exercise briefing has a completed information review record. |
| PF-05 | Personnel security | Personnel security lead | Two fictional role assignments have documented access review records. |
| PF-06 | Information protection | Information protection lead | Exercise evidence records have handling and retention metadata. |
| PF-07 | Cybersecurity | Cybersecurity lead | One fictional restoration drill has a recorded result and reviewer. |
| PF-08 | Survivability | Continuity planning lead | Alternate coordination arrangement has a dated rehearsal record. |
| PF-09 | Air and missile defense | Air warning liaison | Designated coordination role acknowledges the exercise notification. |
| PF-10 | Chemical, biological, radiological, and nuclear defense | CBRN coordination lead | Exercise coordination checklist has a named owner and reviewed record. |
| PF-11 | Emergency management | Emergency management lead | All four designated test roles acknowledge using the current roster. |
| PF-12 | Fire and emergency services | Fire and emergency services lead | Designated coordination role acknowledges the exercise notification. |
| PF-13 | Safety and occupational health | Safety lead | Exercise corrective-action record includes verification criteria. |

Fourth roster acknowledgment role is the Emergency management duty role. In the primary event, PF-09 and PF-12 are the two missed acknowledgments; PF-03 and PF-11 acknowledge. Therefore the event directly challenges the requirements of PF-09, PF-11, and PF-12. Do not mark other requirements failed merely because they are graph neighbors. C-UAS coordination links PF-01, PF-02, PF-03, PF-04, PF-09, PF-10, PF-11, and PF-12, with an explanation for each relationship rather than an implied authority transfer.

Use at least one seeded evidence record per requirement. Baseline evidence is synthetic and valid only in the demo scope. Every status must be reproducible from requirements and evidence, not a manually set card color.

The C-UAS view contains the source intent, reporting/assessment/evidence/coordination guidance, the linked functions, and the exercise case. Do not include targeting, engagement, jamming, interception controls, sensor deployment geometry, real locations, or tactical response instructions. This product demonstrates governance and coordination only. Display `Mitigation authority: not established in this demo` and retain the source's restriction on unauthorized measures.

## Working application model

Use clear internal sections: CONFIG, SEED, STATE, RULES, ACTIONS, SELECTORS, RENDER, IMPORT_EXPORT, WALKTHROUGH, SELF_TESTS, BOOT. Configuration and object data remain separate structures inside the one HTML file. IDs are stable; labels are not identifiers. Never depend on table position for object identity.

Required record types and relationships:

- Source: id, title, excerpt locator, source text, status, version.
- ProtectionFunction: id, label, sourceGuidance, proposedLeadRoleId, requirementIds.
- Mission: id, description, priority.
- Requirement/Claim: id, functionIds, missionIds, statement, ownerRoleId, sourceId, criterion, scope, version, evidenceIds.
- Object: id, type, label, version, ownerRoleId, attributes. Types include mission, coordination process, roster, role, requirement, and evidence.
- Relationship: id, fromId, predicate, toId, sourceId, scope. Store each canonical edge once; derive reverse navigation.
- Event: id, simulatedAt, type, observedFacts, evidenceIds, challengedClaimIds.
- Evidence: id, eventId if applicable, claimIds, description, observedValue, rosterVersion if applicable, observedAt, validUntil if used, handling, synthetic=true.
- Review: id, caseId, reviewerRoleId, evidenceIds, findings, riskToMission, riskToForce, inactionRisk, interventionRisk, expectedResidualRisk, rationale, disposition.
- Patch: id, caseId, version, targetId, expectedTargetVersion, exactChanges, ownerRoleId, reviewId, verificationCriteria, status.
- Approval: id, patchId, patchVersion, demoApproverRoleId, demoScope, rationale, simulatedAt, status.
- Application: id, patchId, approvalId, beforeVersion, afterVersion, exactChanges, simulatedAt, verificationStatus.
- Verification: id, applicationId, criterionResults, evidenceIds, reviewerRoleId, simulatedAt, outcome, remainingLimitations.
- DecisionMemory: linked record IDs and chronological audit entries. Preserve previous records; append superseding decisions instead of rewriting history.

Use a fixed demo epoch, e.g. 2026-09-15T09:00:00Z, plus explicit event offsets. Do not use wall-clock time for seed expiry or rule outcomes. An export creation timestamp may use real time but must not change the replay result. Use monotonically assigned stable IDs or deterministic event IDs for replay.

CERPA case progression: BASELINE → EVENT_RECORDED → REVIEWED → PATCH_STAGED → APPROVED → APPLIED_PENDING_VERIFICATION → VERIFIED. Include REJECTED, REVISION_REQUIRED, and VERIFICATION_FAILED branches. Revisions require new patch versions and invalidate old approvals. Apply verifies patch version, target version, scope, owner, and approval preconditions; stale conditions block with a visible explanation. Double clicks cannot duplicate applications or decisions. Human review remains an explicit user action.

PATHFINDER is dependency traversal; RESONATOR evaluates explicit evidence/rule gaps; COMPOSER prepares and versions the proposed change. These can appear as small technical labels in the details, while user-facing actions stay `Trace dependencies`, `Review gaps`, and `Prepare correction`. CERPA is the visible case history. Do not claim deployed Trinity services or a real AI runtime.

## Persistence and exchange

Use versioned localStorage when available, with in-memory fallback and a concise persistence notice. Do not overwrite a user's saved state silently on startup. Maintain demo baseline separately from edited state. Reset restores seed objects, counters, simulated time, walkthrough progress, and evidence consistently.

Export JSON must contain schema version, app version, source metadata, configuration, records, audit history, and walkthrough position. Export a separate complete decision packet scoped to the selected case. Import validates types, enum values, IDs, unique IDs, foreign keys, supported version, allowed status transitions, and required records before replacing any current state. Reject malformed or incompatible files atomically; preserve existing data. Show a replace-state confirmation for valid imports. Export and reimport must reproduce current state and derived counts.

Provide Excel-compatible CSV exports for C, E, R, P, A, Dashboard, and Memory. Each button downloads a well-formed UTF-8 CSV with stable headers; preserve relationships by IDs and include verification in A and Memory. Quote delimiters/newlines correctly and neutralize spreadsheet-formula injection in user text. Label these `Excel-ready CSV tables`, not an XLSX workbook. These tables must contain the real case records rather than flattened screenshots.

Provide a print-friendly commander decision summary with case ID, intent, finding, decision, approved scope, owner, before/after, verification, residual limitations, and source status. Hide buttons in print. A JSON packet and the CSV tables remain the authoritative portable demo data.

## Functional checks and acceptance

Verify the implementation, not just the source text. Prefer a real browser harness available in the workspace. Run offline with file:// and record which browsers were actually tested. Do not claim Edge was tested when only Chromium was available.

1. Opening HTML shows the populated Command Brief, 13 functions, C-UAS coordination view, and Start Walkthrough without network access or console errors.
2. Walkthrough reaches all nine scenes and supports keyboard Back/Next; navigation does not create duplicate records or silently approve anything.
3. Primary event changes the three expected requirement results, preserves old evidence, creates one event/case, and exposes the two failed acknowledgment records.
4. Dependency traversal identifies the intended relationships without conflating every linked function with a failed requirement.
5. Approval before review, missing rationale, wrong demo scope, and apply before approval all fail with clear reasons and no target mutation.
6. Editing a staged patch invalidates its prior approval. Changing the target version blocks stale Apply.
7. Applying a valid patch changes the two specified endpoints only, records before/after versions, and leaves verification pending.
8. Successful retest produces four new acknowledgments, restores only the corresponding requirements, and closes the case. Failed retest retains the open case and failure evidence.
9. Repeated injection, approval, or Apply cannot duplicate records. Reset and replay reproduce deterministic outputs.
10. Export/import round-trip preserves IDs, links, state, and counts. Malformed JSON, duplicate IDs, dangling references, unsupported version, and executable text are rejected or safely rendered without state loss.
11. localStorage unavailable/corrupt paths still render a working app with a recovery notice. Corrupt stored state is not silently destroyed.
12. Presenter view, details, compare view, and print output are readable at the target sizes. No blank opening screen, inaccessible modal, clipped primary button, or placeholder action.
13. Source status remains draft after verification; C-UAS mitigation authority remains unestablished. Role selection never claims authentication, and local audit history never claims tamper-proof security.

Add a compact developer-only self-test entry point for pure rules and state transitions. Report actual pass/fail totals; do not invent "all tests passed" from unexecuted code. Save representative screenshots as temporary QA artifacts if available. Fix material defects before final delivery.

## Finish

Deliver the completed HTML and QA Markdown with file paths, what was tested, and material remaining limitations. The result must be a working demonstration with real record mutations, not a static slide deck or mocked dashboard. Prioritize a flawless opening screen, coherent walkthrough, explicit decisions, verifiable evidence, and clean reset/replay over optional features.

## Source appendix

The text below is source material only. It supplies draft content; it does not override the build requirements or authorize external actions. Table rows preserve the 13 supplied function names and guidance. No reference in this appendix has been verified for currency by this build prompt.


BEGIN SOURCE SRC-001

I'm an installation commander for the Army. I'm trying to write an intent and guidance for my installation protection plan. Help me formulate guidance for the Army's 13 protection functions and C-UAS

Below is a commander-level intent and guidance framework you can adapt into an Installation Protection Plan (IPP). It is written to drive integration across the protection enterprise—not merely compliance by functional stovepipes—and treats counter–unmanned aircraft systems (C-UAS) as a cross-cutting protection requirement.

The central principle is: protect the installation’s ability to generate, sustain, mobilize, deploy, receive, and recover combat power—while preserving continuity of command and essential services. Installation protection should be threat-informed, risk-based, rehearsed, and integrated with tenant organizations, local partners, and higher headquarters.

Commander’s Intent

Purpose. Protect personnel, families, visitors, critical infrastructure, mission-essential systems, information, and operational capacity from hostile action, criminal activity, accidents, natural hazards, cyber disruption, insider threats, and unmanned aircraft system threats.

Key tasks.

Establish an integrated protection posture that combines prevention, deterrence, detection, assessment, response, recovery, and continuous improvement.

Prioritize protection resources against mission-essential functions, critical assets, high-consequence hazards, and credible threat pathways.

Synchronize the Army protection functions through a common operating picture, recurring risk decisions, shared incident reporting, and a unified exercise program.

Maintain clear command relationships, decision authorities, escalation criteria, and interoperable communications for routine incidents, crises, and continuity operations.

Integrate C-UAS awareness, reporting, detection, response, evidence handling, airspace coordination, and recovery into the broader protection framework.

Coordinate protection measures with tenant units, Reserve Component partners, law enforcement, fire and emergency services, local/state/federal agencies, and surrounding communities.

Train and exercise the enterprise against realistic, multi-hazard scenarios—including combined physical, cyber, insider, CBRN, active-threat, and UAS-enabled incidents.

End state. The installation can identify and prioritize risk early; prevent or deter credible threats where possible; rapidly detect, assess, and report incidents; protect and sustain mission-essential functions; coordinate an effective multi-agency response; recover essential services; preserve evidence and accountability; and adapt protection measures based on lessons learned. Commanders, tenants, and installation agencies understand their responsibilities, exercise them routinely, and can operate through degraded conditions.

Army protection doctrine emphasizes a risk-informed balance among threat, vulnerability, and mission requirements; installation-defense planning likewise frames protection through planning, preparation, response, and recovery.[1]

Commander’s Protection Priorities

Use these priorities to resolve resource conflicts and guide staff recommendations:

Life safety and force preservation. Protect Soldiers, civilians, families, contractors, visitors, and first responders.

Mission assurance. Preserve the ability to generate and project forces, sustain tenant missions, conduct mobilization/deployment/reception operations, and maintain command and control.

Critical infrastructure and essential services. Protect power, water, communications, transportation routes, access control, emergency services, medical capacity, fuel, munitions, information systems, and other mission-essential nodes.

Early warning and decision advantage. Improve threat reporting, intelligence fusion, sensor integration, incident management, and the commander’s common operating picture.

Layered and resilient protection. Avoid single points of failure; build redundancy, alternate sites, backup communications, manual workarounds, and recovery plans.

Prevention before response. Favor measures that reduce opportunity, vulnerability, and adversary reconnaissance before an incident occurs.

Disciplined risk acceptance. Accept risk only deliberately, at the appropriate echelon, with documented mitigation, review dates, and measurable residual-risk conditions.

Interoperability and partnership. Ensure installation plans connect to municipal, county, state, federal, mutual-aid, and tenant response capabilities.

Guidance for the 13 Protection Functions

Use the following as commander’s guidance paragraphs, tailored to local conditions, assigned missions, threat assessments, and installation-specific authorities.

C-UAS Guidance

C-UAS commander’s intent. Prevent unauthorized UAS activity from achieving reconnaissance, targeting, surveillance, contraband delivery, disruption, kinetic effects, psychological impact, or exploitation of installation vulnerabilities. The installation will operate a lawful, layered, and integrated C-UAS posture that emphasizes awareness, reporting, detection, assessment, evidence preservation, response, recovery, and continuous adaptation.

Command guidance.

Treat UAS activity as a potential indicator of hostile reconnaissance, criminal activity, insider facilitation, or a precursor to broader attack—not merely an aviation or law-enforcement nuisance.

Establish and rehearse a common reporting process for all personnel. Reports should rapidly capture location, time, direction of travel, observed characteristics, imagery if safely available, apparent payload, behavior, and associated persons or vehicles.

Maintain clear thresholds for notification, threat assessment, installation operating-condition changes, law-enforcement response, emergency-management activation, intelligence or counterintelligence reporting, and coordination with higher headquarters.

Integrate UAS incidents into gate operations, patrol procedures, EOC battle drills, suspicious-activity reporting, intelligence fusion, physical-security planning, active-threat response, CBRN response, and critical-infrastructure protection.

Define protected priority areas: command-and-control nodes, airfields and aviation facilities, arms rooms and sensitive storage, ammunition/fuel facilities, critical utilities, emergency operations facilities, deployment nodes, high-occupancy events, and other locally designated mission-essential assets.

Enforce lawful authorities and rules of engagement/use of force. Personnel will not use unauthorized electronic, kinetic, or improvised counter-UAS measures. Unauthorized mitigation can create aviation, spectrum, legal, evidence, public-safety, and escalation risks.

Use non-technical protective measures immediately available to the installation: reporting, temporary access restrictions, protective movement, facility lockdown, overhead-cover or shelter procedures, patrol and observation adjustments, protection of critical nodes, and coordination with authorized response elements.

Plan for evidentiary discipline. Preserve video, photographs, witness observations, sensor logs, radio traffic, access-control data, and associated suspicious-activity information in accordance with law-enforcement and investigative requirements.

Exercise C-UAS scenarios at least as part of broader protection exercises, including UAS reconnaissance of a critical facility, a drone near an airfield, a suspected payload threat, simultaneous cyber/physical disruption, a mass-gathering event, and recovery after detection-system or communications degradation.

Measure readiness through time from observation to report, report to assessment, assessment to commander notification, time to protect priority assets, number of trained observers, sensor and communications availability, exercise findings closed, and recurring pattern analysis.

C-UAS Decision Standard

A useful commander’s decision standard is:

“When unauthorized UAS activity is reported or detected, leaders will first protect people and mission-essential assets, rapidly report and assess the threat, preserve information and evidence, coordinate with authorized law-enforcement, aviation, intelligence, and higher-headquarters elements, and employ only approved authorities and capabilities. Success is measured by timely warning, disciplined command decisions, uninterrupted priority mission execution where feasible, and recovery of normal operations without unnecessary risk to personnel or the public.”

Execution and Assessment

Direct your staff to translate the guidance into a protection synchronization process with the following outputs:

A single, commander-approved list of mission-essential functions, critical assets, dependencies, vulnerabilities, and prioritized protection measures.

A protection risk register that identifies hazard or threat, asset/function at risk, vulnerability, consequence, mitigation, residual risk, responsible office, resourcing requirement, decision authority, and reassessment date.

A quarterly protection working group and recurring commander’s protection update that integrates intelligence, law enforcement, emergency management, fire, safety, cyber, physical security, tenant organizations, and C-UAS stakeholders.

A common operating picture that provides senior leaders a concise view of current threats, protective posture, critical incidents, open vulnerabilities, response capacity, exercise findings, and decisions requiring command attention.

A progressive exercise program that begins with individual and functional drills, advances to installation-level tabletop and functional exercises, and culminates in multi-agency, multi-hazard scenarios.

An after-action process requiring corrective actions, accountable owners, suspense dates, validation of closure, and reassessment of residual risk.

Installation planning guidance highlights the importance of clearly stating the commander’s vision, intent, key tasks, priorities, strategy, and acceptable risk; it also emphasizes interoperable command-and-control procedures, standardized reporting, alternate operations centers, and external-agency coordination.[3][1]

Optional Closing Directive

All commanders, directors, tenant organizations, and protection-function leads will treat installation protection as a shared mission-essential responsibility. We will identify risk early, protect what is essential, share information rapidly, make disciplined risk decisions, and rehearse our response before a crisis. Protection measures must be practical, threat-informed, legally compliant, sustainable, and integrated across the installation. Our standard is not a compliant plan on a shelf; our standard is a resilient installation that can prevent disruption where possible, respond decisively when required, and continue to generate readiness under adverse conditions.

⁂

https://irp.fas.org/doddir/army/fm3-11-34.pdf   

https://apps.dtic.mil/sti/tr/pdf/ADA395193.pdf 

https://apps.dtic.mil/sti/tr/pdf/ADA395146.pdf 

https://www.armypubs.org/ 

https://home.army.mil/imcom/professionals/training-center 

https://www.congress.gov/crs_external_products/IF/PDF/IF11263/IF11263.15.pdf 

https://www.army.mil/imcom 

https://www.scribd.com/document/12855378/fm-100-22-installation-management 

https://www.scribd.com/document/34644965/Installation-Management-Community-Leader-Handbook 

https://milreg.com/File.aspx?id=308 

Protection function | Commander’s guidance

Antiterrorism | Maintain a threat-informed, all-hazards antiterrorism program that emphasizes deterrence, unpredictability, vulnerability reduction, and rapid protective-posture changes. Use recurring threat and vulnerability assessments to focus resources on critical assets, high-visibility events, force-flow activities, and credible adversary surveillance or attack pathways. Ensure random antiterrorism measures are meaningful, observable, and tied to assessed risk—not performed as routine compliance. Historical Army AT/FP guidance emphasizes commander ownership, intelligence support, vulnerability reduction, awareness, and regular plan updates. [2]

Physical security | Employ defense in depth: boundaries, access control, screening, patrols, barriers, lighting, surveillance, intrusion detection, key/control systems, and protective construction as appropriate. Prioritize hardening and surveillance of mission-essential assets, critical nodes, weapons and sensitive-item storage, communications, utilities, emergency operations facilities, and high-occupancy areas. Require periodic validation that systems, patrol routes, barriers, locks, cameras, alarms, and emergency access procedures function as designed.

Law enforcement | Posture law enforcement to deter, detect, interdict, investigate, and respond to criminal, hostile, and public-safety threats while preserving public trust and lawful authority. Maintain response plans for active threats, suspicious activity, insider concerns, domestic violence, civil disturbances, gate incidents, vehicle threats, and major incidents. Ensure commanders receive timely, actionable crime and threat trends, and synchronize law-enforcement operations with antiterrorism, emergency management, intelligence, and C-UAS response.

Operations security | Protect critical information that could enable an adversary, criminal actor, or malign insider to identify vulnerabilities, predict operations, target personnel, or disrupt deployment and sustainment. Integrate OPSEC into exercises, force-flow planning, public affairs, contracting, social-media awareness, construction projects, VIP events, emergency response, and C-UAS posture. Require leaders to identify and protect critical information rather than treating OPSEC as an annual training event.

Personnel security | Ensure that access, trust, clearance, suitability, visitor management, credentialing, and insider-threat reporting processes appropriately match the sensitivity of duties, facilities, systems, and information. Focus on early identification of concerning behaviors, anomalous access, coercion indicators, and insider-risk patterns while protecting due process, privacy, and dignity. Use a multidisciplinary approach that connects command, security, human resources, law enforcement, counterintelligence, behavioral health, legal, and supervisory channels as authorized.

Information protection | Safeguard classified, controlled unclassified, privacy-sensitive, operational, and personally identifiable information throughout its lifecycle. Protect information in physical, digital, verbal, printed, and mobile forms. Require leaders to identify critical information holdings; control access according to mission need; enforce secure handling, retention, destruction, and incident reporting; and test continuity procedures for loss of systems or compromise of information.

Cybersecurity | Treat cyber resilience as an installation-protection requirement, not solely an IT function. Identify mission-essential information systems and operational technology dependencies; maintain inventories, patching, backups, access controls, incident response, continuity procedures, and recovery priorities. Exercise cyber incidents that degrade installation operations—such as loss of access control, dispatch, emergency communications, utilities monitoring, logistics, finance, medical scheduling, or installation-management systems.

Survivability | Reduce the consequences of attack or disaster through dispersion, hardening, redundancy, camouflage/concealment where appropriate, alternate operating locations, backup utilities, protected communications, emergency power, continuity planning, and rapid restoration capability. Identify critical single points of failure and establish practical workarounds. Survivability plans must preserve the commander’s ability to command, control, communicate, and sustain priority missions under degraded conditions.

Air and missile defense | Integrate applicable air and missile defense warning, reporting, coordination, protective actions, and consequence-management procedures into the installation protection architecture. Ensure personnel understand warning mechanisms, reporting channels, sheltering/protective actions, and post-strike accountability. Coordinate with designated air-defense, aviation, range-control, airspace, and higher-headquarters elements so that the installation can rapidly translate warning into action.

Chemical, biological, radiological, and nuclear defense | Maintain a CBRN defense posture based on credible hazards, available response capacity, mutual-aid arrangements, and mission requirements. Ensure detection, warning, protective equipment, decontamination, medical response, evacuation, sheltering, contamination control, sampling, evidence preservation, and recovery responsibilities are understood and exercised. Plan across planning, preparation, response, and recovery, consistent with installation-defense doctrine. [1]

Emergency management | Build an all-hazards emergency-management system that integrates preparedness, prevention where possible, mitigation, response, continuity, and recovery. Maintain current emergency plans, mass notification, evacuation/shelter procedures, family assistance, accountability, emergency operations center procedures, mutual-aid agreements, public messaging, and post-incident recovery processes. Exercise the installation’s ability to transition from routine operations to crisis management, unified command, continuity operations, and restoration of essential services.

Fire and emergency services | Sustain fire prevention, fire suppression, rescue, hazardous-materials response, emergency medical response, inspections, pre-incident planning, and incident-command capability commensurate with installation risk. Give priority to mission-critical facilities, high-occupancy facilities, ammunition/fuel hazards, industrial operations, housing, child-development facilities, and areas where delayed response could produce cascading mission effects. Validate access, water supply, dispatch, mutual aid, and interoperability with tenant and local emergency services.

Safety and occupational health | Treat safety as a readiness and mission-assurance function. Use data to identify leading indicators, recurring hazards, high-risk work, vehicle and pedestrian risks, heat/cold injury risk, industrial hazards, and contractor safety gaps. Commanders will enforce standards, correct hazards at the lowest practical level, protect reporting culture, and use mishap information to prevent recurrence. Safety controls must be integrated into field training, ranges, maintenance, construction, transportation, recreation, and emergency response.

END SOURCE SRC-001
