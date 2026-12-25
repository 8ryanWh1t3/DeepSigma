# Earlier versions and experiments

**Looking for current software?** Start with the [active components](../docs/components.md#active) or [run the decision replay](../README.md#run-the-example). These files preserve earlier behavior for comparison. Their test reports apply only to the versions shown.

## Which source should I use?

| Earlier version | Former location | Where to start today |
|---|---|---|
| [pyAltCog 0.1.0](pyAltCog-0.1.0/) | `pyAltCog/dist/` and build records | [pyAltCog source](../pyAltCog/) checks for stale scores before promotion. |
| [pyDOGE 0.1.0](pyDOGE-0.1.0/) | `pyDOGE/dist/`, build output and metadata | [pyDOGE source](../pyDOGE/) preserves an independent snapshot of the evidence. |
| [pyONTOLOGY 0.1.0](pyONTOLOGY-0.1.0/) | `pyONTOLOGY/dist/` and build report | [pyONTOLOGY source](../pyONTOLOGY/) checks tied matches before creating a concept. |
| [Decision Operations Ontology 0.2](DOO-0.2/) | `DOO/` | Review the [0.3 draft](../DOO_v0.3/) and [migration notes](../DOO_v0.3/migration/). |

The three 0.1.0 directories contain earlier build artifacts. Each keeps the original wheel in its own `dist/` folder. For source versions and reuse terms, see the [component catalog](../docs/components.md).

## VINCULUM

The pyLib versions share the `vinculum` import name. Use a separate environment for each version you compare. The runtime harness has a separate purpose despite sharing a version number with pyLib.

| Preserved version | Former location | What it contains |
|---|---|---|
| [pyLib 0.4.0](vinculum-pylib-0.4.0/) | `pyVinculum/` | Governance records and decision handoff |
| [pyLib 0.5.0](vinculum-pylib-0.5.0/) | `PyVinculum-v0.5.0/` | Language and numerical constraints |
| [pyLib 0.5.2](vinculum-pylib-0.5.2/) | `pyVINCULUM-v0.5.2/` | Uncertainty in comparisons |
| [Runtime 0.5.0](vinculum-runtime-0.5.0/M_README.md) | `M/` | Model adapters, context limits and human escalation |

The [Folding integration test](../VINCULUM_FOLDING_ADDON_v0.1.0/tests/test_host_integration.py) still needs the [0.7.0 host](../vinculum-pylib-v0.7.0/). The [0.8.2 candidate](../v82_ACCEPTANCE.md) awaits a separate release decision. The [Core build](../OPENSHELL/prepare_core.py) still reads its original 2.1.2 wheel. Both [required inputs](../docs/components.md#required-inputs) stay in place.
