# Deep Sigma

**Deep Sigma helps teams check why a decision was made, who had authority to act and whether the action worked.**

A museum operator marks a catalog error fixed. **Who checked?** Deep Sigma replays the recorded steps against the rules. If the independent auditor’s observation is missing, the case stays on **HOLD**.

[Run the Python demo](#run-the-example) to see three outcomes. A **CLOSED** result means the fictional case passed its checks. The replay cannot authorize or apply a change.

**Prefer a browser?** [Explore four offline EDGE demos](public_demo/edge/README.md). Start with an 82-inch draft that should say 82 feet. [Find a specific EDGE file](public_demo/edge/FILES.md) by name or topic.

## Read the replay

In [one catalog correction](docs/evidence.md#what-closes-the-catalog-case), a reviewer approves the fix at hour 4, an operator applies it at hour 5, and an auditor checks the result at hour 6. The record ends with a lesson at hour 7.

Could the auditor verify a case they once owned? **No.** Even a temporary assignment through verification puts the replay on **HOLD**. Returning the case to the curator preserves that history.

The demo runs three versions of that story.

| Result | What the reviewer learns |
|---|---|
| **CLOSED** | An independent observation confirms the fix. The history includes a lesson. |
| **HOLD** | All eight records are present, but the observation is missing. The team still needs evidence. |
| **REVIEW** | The evidence changed first, then the goal. The reviewer can see both changes even after the patch reversed them. |

## Run the example

**[Starter distribution is paused](starter/README.md).** Windows flagged the earlier ZIP. Do not download or run that archive. The commands below use the source checkout.

Use Python 3.11 or newer with `venv` and an internet connection for the dependency. Start in the repository root, the folder containing `public_demo`. Choose one set of commands. Each creates its own environment without needing activation.

<details>
<summary>Need a copy of the source?</summary>

For a smaller checkout, use a recent version of Git. These commands get the README and demos from the default branch.

```sh
git clone --depth 1 --filter=blob:none --sparse https://github.com/8ryanWh1t3/DeepSigma.git
cd DeepSigma
git sparse-checkout set --no-cone '/README.md' '/public_demo/' '!/public_demo/edge/archive/*' '/public_demo/edge/archive/index.html'
```

The smaller checkout includes the guided demos and an archive setup page. To add the historical files, run `git sparse-checkout set --no-cone '/README.md' '/public_demo/'` from the repository root, then reload the archive. To get the entire repository, use `git sparse-checkout disable`.

</details>

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install rdflib==7.6.0
.venv/bin/python -m public_demo
```

**Windows PowerShell**

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install rdflib==7.6.0
.\.venv\Scripts\python.exe -m public_demo
```

Expect **CLOSED**, **HOLD** and **REVIEW**, in that order. Add `--json` to the last command to inspect each decision record. The demo runs offline after setup.

## Follow one decision

**Activity** records what happened. **Structure** identifies the decision and who held each role. **Governance** uses Python rules called **Physics** to check whether each person had authority when they acted.

```mermaid
flowchart TD
    A["Activity · CERPA JSON"] --> P["Physics · Python checks"]
    S["Structure · World model TTL"] --> P
    P --> H["HOLD · Failed check"]
    P --> R["REVIEW · Drift"]
    P --> C["CLOSED · Verified"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,S input
    class P check
    class H,R flag
    class C pass
    linkStyle default stroke:#436752,stroke-width:2px
```

| I want to… | Start here |
|---|---|
| Trace a result back to the rules | [How the three layers work](docs/decision-replay.md) |
| Find another example or a component | [Repository map](docs/README.md) |
| Explore illustrated concepts | [Teaching graphics](docs/workbook-graphics.md) |
| Understand what has been implemented and tested | [Public design status](docs/design-status.md) |

## Verify a checkout

<details>
<summary>Full checks for contributors</summary>

Use a full checkout with Python 3.11+ and Node.js 22+. If you used the smaller checkout above, run `git sparse-checkout disable` first.

```sh
python -m pip install -r tools/requirements-test.txt
python -m playwright install --only-shell chromium
python tools/component_catalog.py check
python tools/diagrams.py check
python tools/public_sync.py check
python tools/verify.py
```

The [offline browser tests](tests/test_edge.py) use Chromium for the four guided demos and the separate [Doctrine Canvas reference](public_demo/edge/README.md#more-tools-and-earlier-builds). Set `EDGE_CHROMIUM` to an existing Chromium executable to use it in place of the Playwright browser install.

[GitHub Actions](.github/workflows/verify.yml) checks [six packages against both source and installed wheels](docs/build-checks.md), including the [Cartography reference](docs/build-checks.md#what-does-a-missing-route-mean), and runs the Linux filesystem cases. Follow the [sync checklist](PUBLIC_SYNC.md) when changing a component. The [component notices](docs/README.md#component-notices) describe the different terms that apply across this repository.

</details>
