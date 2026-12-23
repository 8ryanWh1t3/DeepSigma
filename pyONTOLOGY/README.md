# Deep Sigma pyOntology v0.1.2

**Modular ontology federation that prevents ontology silos without forcing one giant ontology.**

> Local ontology. Enterprise meaning.

## What it does

- Loads RDF / OWL / SKOS Turtle modules.
- Registers module identity, namespace, owner, version, authority, dependencies and fingerprints.
- Builds a searchable enterprise semantic registry.
- Detects same-label/different-URI semantic collisions across modules.
- Discovers candidate cross-module bridges without auto-asserting equivalence.
- Gates creation of new concepts with `REUSE / LINK / SPECIALIZE / REVIEW / CREATE` guidance.
- Preserves human authority over semantic equivalence.
- Detects ontology drift with graph + term-level diffs.
- Supports optional SHACL validation.
- Provides a CLI for pipeline use.

## Install

Run this in `pyONTOLOGY/` with Python 3.10 or newer. Installation includes RDFLib 7 or newer.

```bash
python -m pip install -e .
```

**Archive.** The wheel at `dist/deep_sigma_pyontology-0.1.0-py3-none-any.whl`, its checksum and `BUILD_REPORT.md` belong to v0.1.0. That wheel predates the fix for order-dependent creation decisions.

Optional SHACL:

```bash
python -m pip install -e '.[shacl]'
```

## Quick start

```python
from pyontology import Fabric, OntologyModule

fabric = Fabric("deep-sigma")

core = OntologyModule.load(
    "examples/ontologies/coherence_ops_v2.ttl",
    "examples/manifests/coherence_ops_v2.module.json",
)

lenses = OntologyModule.load(
    "examples/ontologies/coherence_ops_lenses_v2.1.ttl",
    "examples/manifests/coherence_ops_lenses_v2.1.module.json",
)

fabric.register(core)
fabric.register(lenses)

print(fabric.search("decision"))
print(fabric.detect_collisions())
print(fabric.discover_bridges(threshold=0.85, limit=5))
```

## Prevent a new silo

```python
proposal = fabric.propose_concept(
    target_module=lenses.manifest.module_id,
    label="Decision",
    kind="Class",
)

print(proposal.recommended_action)
# REUSE / LINK / SPECIALIZE / REVIEW / CREATE
```

The supplied core ontology already defines Decision. The following check demonstrates how the gate blocks a duplicate in the lenses module.

```python
from pyontology import SemanticCollisionError

try:
    fabric.add_concept(
        target_module=lenses.manifest.module_id,
        uri="https://example.org/lenses#Decision",
        label="Decision",
        mode="CHECK_FIRST",
    )
except SemanticCollisionError as exc:
    print(exc)
finally:
    fabric.close()
```

If overlapping enterprise meaning exists, `SemanticCollisionError` is raised until a human explicitly chooses the semantic posture.

## CLI

```bash
pyontology inspect ontology.ttl
pyontology validate a.ttl b.ttl
pyontology collisions a.ttl b.ttl
pyontology bridges --threshold 0.85 a.ttl b.ttl
pyontology search "installation" a.ttl b.ttl
pyontology diff old.ttl new.ttl
```

## Current boundaries

Version 0.1.2 checks term kinds across all exact external labels or, when there is no exact match, across the highest-scoring ties. A class and a property with the same label require `REVIEW`. The [concept decision diagram](../docs/build-checks.md#when-can-a-term-be-reused) shows the order of the checks. A reviewer decides whether to accept a proposed bridge or merge concepts. Enterprise authority and triplestore management stay with the host system.

## CI semantic gate

Use the creation gate in a build pipeline before minting a new enterprise URI:

```bash
pyontology gate-create \
  --target-module coherence_ops_lenses_v2.1 \
  --label "Decision" \
  examples/ontologies/coherence_ops_v2.ttl \
  examples/ontologies/coherence_ops_lenses_v2.1.ttl
```

The CLI uses each filename stem as the module ID when loading Turtle files without manifests. The Python example uses the IDs from the manifests. The gate evaluates all qualifying matches before displaying up to 12 candidates, including the decisive external match.

The example should return `REUSE` and exit code `3`. Exit code `0` allows creation, `2` indicates an invalid target or invocation, and `3` requires a governed decision. Run `python -B -m unittest discover -s tests` after installation to verify the current source.
