# Provenance Lockstep Architecture

```text
BUILD_IDENTITY
├── productName = RESONATOR EDGE
├── productVersion = 0.9.5
├── engineId = RESONATOR_SEMANTIC_COVERAGE
├── engineVersion = 0.9.5
├── buildId = RESONATOR_EDGE_v0_9_5_PROVENANCE_LOCKSTEP_RC
└── lineage
    ├── derivedFrom = RESONATOR EDGE v0.9.4
    ├── rendererCompatibilityBaseline = RESONATOR EDGE v0.8.3
    └── originalClauseEngineLineage = PS2E v0.8.x
```

Current identity propagates to UI, runtime evidence, Excel metadata, schemas, filenames, manifests, and checkpoint evidence. Historical lineage remains visible but can no longer masquerade as the current release identity.
