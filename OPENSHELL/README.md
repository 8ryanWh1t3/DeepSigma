# Deep Sigma Core with OpenShell

This directory builds the local distribution `deepsigma==2.1.2+reconciled.2` from the preserved 2.1.2 wheel and the maintained source and data here. The bridge version remains 0.1.0. The original upstream checkout and full historical test suite are absent. Treat [the original build report](BUILD_MANIFEST.md) as historical evidence.

## Start from a fresh checkout

Run these commands from `OPENSHELL/` with a new Python 3.10+ virtual environment active. Use Python 3.11+ for the optional OpenShell SDK. No live gateway or SDK is needed for compilation, the demo or these tests.

```sh
python prepare_core.py
python -m pip install -e ".[dev]"
python -m pytest -q tests
python -m core.cli demo
python -m core.openshell.cli compile examples/openshell_agent_mission.yaml --out sample-policy.yaml --dko-out sample-contract.json
```

The standard editable install also runs preparation automatically. Offline preparation requires only Python and the included wheel. For offline installation, preinstall setuptools 77 or newer, wheel, jsonschema, referencing 0.35 or newer, PyYAML 6 or newer and pytest 7 or newer with their dependencies. Then use `python -m pip install --no-index --no-build-isolation --no-deps -e .`. The build does not retrieve a missing base or bundle dependencies.

## Validation and routing

The package includes JSON schemas and synthetic payment-service examples for claims, decision episodes, drift signals and patches. A missing schema produces `valid=False` and an explanation that validation could not run. Check the returned error before deciding whether a record needs correction or a schema needs to be supplied.

The FEEDS table describes 67 functions and 73 events. The routing and event schemas recognize AuthorityOps (`AUTH`) and ParadoxOps (`PDX`) alongside the original families. Tests check declared references and method registration, without executing handlers. Use each domain mode's `handle` method with a function ID. Dotted names in the table describe registered methods.

The all-zero `contractFingerprint` in the supplied table is a placeholder. Neither that field nor a successful schema check establishes the source or integrity of the table. If the table is absent, `load_routing_table()` raises `FileNotFoundError`. The contract validator reports `valid=False` when it reaches that step.

## Build and verify the distributions

Use an environment with setuptools 77 or newer and wheel available. Run from `OPENSHELL/`.

```sh
python -m pip wheel --no-index --no-deps --no-build-isolation . -w wheelhouse
python prepare_core.py --verify-wheel wheelhouse/deepsigma-2.1.2+reconciled.2-py3-none-any.whl
python -c "from setuptools.build_meta import build_sdist; build_sdist('wheelhouse')"
python prepare_core.py --verify-sdist wheelhouse/deepsigma-2.1.2+reconciled.2.tar.gz
python -m pip wheel --no-index --no-deps --no-build-isolation --no-cache-dir -w rebuilt wheelhouse/deepsigma-2.1.2+reconciled.2.tar.gz
python prepare_core.py --verify-wheel rebuilt/deepsigma-2.1.2+reconciled.2-py3-none-any.whl
```

To test the wheel, activate a second clean environment with the runtime and test dependencies. Use the following commands from `OPENSHELL/`. The isolated Python process excludes local source paths. Check that the printed import path points inside the second environment.

```sh
python -m pip install --no-index --no-deps wheelhouse/deepsigma-2.1.2+reconciled.2-py3-none-any.whl
python -I -c "import core; print(core.__version__, core.__file__)"
python -I -m pytest --import-mode=importlib -q tests
python -I -m core.cli demo
```

## Provenance and boundaries

* The pinned input is `dist/deepsigma-2.1.2-py3-none-any.whl`, SHA-256 `8e7d994e4b8d6588c244b5591d2aa52d307cbc66d904613cfd1938e475d4dce3`. The digest checks byte identity. It does not authenticate the original publisher.
* Preparation restores 183 files under `src/core/`, including 130 Python files and 53 data files. The 11 tracked OpenShell modules and `src/core/scoring.py` take precedence. Four schemas, four examples and the FEEDS routing table bring the package to 204 files. The preparation script updates validation, the two FEEDS schemas and diagnostic labels while preserving the original wheel.
* The legacy four-dimensional Core score supports historical comparisons. The CLI and the standalone drift demonstration label this diagnostic, including the generated Mermaid diagram. Score metadata includes `formula=core_diagnostic_4_legacy` and `organizational_ci=false`. Fixed inputs reproduce the scores. Each report's `computed_at` records the run time, so the report bytes can change. Keep the organizational eight-dimensional index separate.
* Generated files are ignored by Git. Preparation stops on an altered baseline, a missing maintained file or conflicts with existing generated files. Preserve local work before retrying in a clean directory. Implement future changes in tracked overlays or the preparation code.
* `pyproject.modified.toml` and the historical patch are provenance records. The active build uses `pyproject.toml` and `setup.py`. See [the integration guide](docs/architecture/openshell_integration.md) for the bridge contract.
