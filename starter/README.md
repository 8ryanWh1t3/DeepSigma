# Replay a Deep Sigma decision

An operator fixed the catalog. What evidence would convince you the case can close? Run the same decision with three different histories, then inspect the receipts that explain each result.

## Start from the download

Use Python 3.11 or newer. Download the starter ZIP and its SHA-256 checksum together from the [repository homepage](https://github.com/8ryanWh1t3/DeepSigma#run-the-replay). If you already extracted the archive, skip to installation.

From the directory containing both downloads, verify the archive before extracting it. Stop if verification fails.

```sh
python -c "from pathlib import Path; import hashlib, sys; p = Path('deep-sigma-starter.zip'); sys.exit(0 if hashlib.sha256(p.read_bytes()).hexdigest() == Path(str(p)+'.sha256').read_text().split()[0] else 'Checksum mismatch')"
python -m zipfile -e deep-sigma-starter.zip .
cd deep-sigma-starter
```

If your system uses `python3`, substitute that command for `python` when checking and extracting the download.

## Install once

In the extracted folder containing `requirements.txt` and `public_demo`, create a virtual environment. The initial installation needs a package index or local wheels. The examples then run offline.

**Windows PowerShell**

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m public_demo
```

**macOS or Linux**

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m public_demo
```

## Read the results

| Case | Result | Explanation |
|---|---|---|
| Complete | CLOSED | The observer confirms the correction and records the lesson. |
| Missing observation | HOLD | The record of applying the patch cannot establish its effect. |
| Drift and return | REVIEW | By review, both intent and evidence basis differed from the claim. Returning to the starting point preserves the earlier warning. |

## Explore the evidence

In an active virtual environment, run any of the commands below. Otherwise replace `python` with the interpreter path used above.

```sh
python -m public_demo --json
python -m public_demo ci8
python -m public_demo ci8 --json
python -m public_demo.replay
```

The first command prints every receipt. Compare the drift case's first four displacements of 0, 1, 2 and 0. The separate CI8 example uses eight synthetic measurements to produce **84.5 out of 100**. Remove patch latency and it reports **WITHHELD**. The last command prints the original case alone.

The replay reads `public_demo/episode.json` and `public_demo/world.ttl`. It never applies a change. The warning can prompt review only. See [NOTICE.md](NOTICE.md) for component terms.
