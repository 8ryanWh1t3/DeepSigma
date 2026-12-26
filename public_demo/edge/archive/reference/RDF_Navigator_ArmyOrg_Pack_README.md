# RDF Navigator — Army Org Domain Pack (v0.1)

**Scope:** Army Org RDF Modeling Pack — now baked into RDF Navigator as an additive in-engine capability (object types, predicates, profiles, joins, synthetic seed, validation rules, Help/Standards sections, and an export report). This JSON file is the portable export of the same pack for use in other tools.

**Time model:** FY snapshots. Each fiscal year is its own Triple Group Profile, cloned from these structural patterns. Every relationship can carry `valid_from`, `valid_to`, `source_document`, and `confidence` as qualifiers.

**Data policy (hard rule):** Public structure and synthetic identifiers only. No non-public HQDA / OPMG / ARA internal data, no real physical-security program data, and no comprehensive real-world order of battle (aggregate/mosaic sensitivity). This pack ships **no real Army unit data**. It includes synthetic example objects and triples for demonstration and testing only.

**Separation:** This is a standalone domain pack. It does not touch the Coherence Ops seed or its open canonical-names item.

---

## How to load

Two paths in the Import Center:

- **Additive (recommended):** mode `profile-only`, commit; then mode `join-only`, commit. This keeps any existing data and adds the 11 Army profiles + 9 joins.
- **Replace:** mode `full-graph` wipes current profiles/joins and loads only this pack.

In the app, the pack **auto-seeds** in fresh data and is also available via Export Center → "Load Army Org Pack" for existing data. The seed is complete and synthetic, so a fresh load shows **zero avoidable validation warnings**.

---

## Object types (23)

`ArmyUnit`, `Command`, `Headquarters`, `Installation`, `Garrison`, `TenantUnit`, `Directorate`, `Division`, `Brigade`, `Battalion`, `Company`, `UIC`, `Region`, `Component`, `Mission`, `Requirement`, `Regulation`, `Report`, `Benchmark`, `AuthorityRelationship`, `SourceDocument`, `TimeBoundRelationship`

These extend (do not replace) the engine's built-in object types.

## Predicates (30)

Grouped by kind. Qualifier predicates apply to any relationship.

- **Identity:** `has_uic`, `has_unit_name`, `has_acronym`, `has_echelon`, `has_unit_type`, `has_component`
- **Command:** `reports_to`, `assigned_to`, `subordinate_to`, `parent_command`, `higher_headquarters`
- **Installation:** `garrisoned_by`, `tenant_of`
- **Geography:** `located_at`, `stationed_at`, `has_region`
- **Support:** `supports`, `supported_by`
- **Authority:** `responsible_for`, `has_authority_type`
- **Compliance:** `complies_with`, `owns_requirement`, `reports_metric_to`
- **Crosswalk:** `same_as`, `formerly_known_as`
- **Lifecycle:** `has_status`
- **Qualifiers (apply anywhere):** `valid_from`, `valid_to`, `source_document`, `confidence`

---

## Profiles (11) and their template patterns

Each pattern is `subjectRole | predicate | objectRole`.

1. **Army Unit Identity** — canonical unit identity. `ArmyUnit has_uic UIC`, `ArmyUnit has_unit_name Text`, `ArmyUnit has_echelon Text`, `ArmyUnit has_unit_type Text`, `ArmyUnit has_status Text`.
2. **Army Command Hierarchy** — administrative/force-structure chain. `ArmyUnit assigned_to Command`, `ArmyUnit reports_to Command`, `ArmyUnit higher_headquarters Headquarters`, `ArmyUnit parent_command Command`.
3. **Installation-Garrison** — installation support and region. `Installation garrisoned_by Garrison`, `Installation has_region Region`, `ArmyUnit located_at Installation`.
4. **Tenant Unit** — tenant-to-host and supporting garrison. `TenantUnit tenant_of Installation`, `TenantUnit supported_by Garrison`, `TenantUnit located_at Installation`.
5. **UIC Resolution** — UIC anchor with alias resolution. `ArmyUnit has_uic UIC`, `ArmyUnit same_as ArmyUnit`, `ArmyUnit formerly_known_as Text`, `ArmyUnit has_acronym Text`.
6. **Reporting Chain** — typed reporting with authority and validity. `ArmyUnit reports_to Command`, `ArmyUnit reports_metric_to Command`, `ArmyUnit has_authority_type AuthorityRelationship`, `ArmyUnit valid_from Date`.
7. **Authority Relationship** — who owns the decision. `ArmyUnit has_authority_type AuthorityRelationship`, `Command responsible_for Requirement`, `Command supports ArmyUnit`, `ArmyUnit supported_by Command`.
8. **Mission Support** — unit-to-mission support. `ArmyUnit supports Mission`, `ArmyUnit supported_by Command`, `ArmyUnit assigned_to Mission`.
9. **Compliance Ownership** — regulation compliance and requirement ownership. `ArmyUnit complies_with Regulation`, `Directorate owns_requirement Requirement`, `Directorate responsible_for Requirement`, `ArmyUnit reports_metric_to Command`.
10. **Geographic Region** — region, station, component. `Installation has_region Region`, `ArmyUnit stationed_at Installation`, `ArmyUnit has_component Component`, `ArmyUnit located_at Installation`.
11. **APPA Benchmark Ownership** — benchmark ownership and routing. `Directorate responsible_for Benchmark`, `Directorate owns_requirement Requirement`, `Benchmark reports_metric_to Command`, `Benchmark source_document SourceDocument`.

---

## Profile joins (9)

| Source | Predicate | Target | Type |
|---|---|---|---|
| UIC Resolution | identifies | Army Unit Identity | Reference |
| Army Unit Identity | assigned_to | Army Command Hierarchy | Reference |
| Installation-Garrison | hosts | Tenant Unit | Reference |
| Geographic Region | locates | Installation-Garrison | Reference |
| Authority Relationship | governs | Army Command Hierarchy | Authority |
| Reporting Chain | carries_authority | Authority Relationship | Authority |
| Compliance Ownership | owned_by | Reporting Chain | Reference |
| Mission Support | draws_from | Army Command Hierarchy | Reference |
| APPA Benchmark Ownership | maps_to | Installation-Garrison | Reference |

All profiles share the `Army` domain, so joins among them are not flagged cross-domain; authority joins additionally carry the `authority` tag.

---

## What comes next (not in this artifact)

- **P2** — Army-specific SHACL / QC rules (no parent command, two active admin parents, UIC reused, tenant without garrison, echelon/type mismatch, reporting chain skip).
- **P3** — a synthetic worked example (one corps, a division, an installation + garrison, a few tenant units and UICs, one or two FY-snapshot realignments) to populate these templates end-to-end.
- **P4** — UIC/alias resolution behavior and source crosswalk.
- **P5** — confirm the existing exports (TTL / TriG / N-Quads / JSON-LD / Neo4j / SPARQL / SHACL) carry the Army graph.
