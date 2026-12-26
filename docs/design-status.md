# Public design status

[Home](../README.md) · [Replay](decision-replay.md) · [Coherence Index](coherence.md) · [Public baseline](../public-baseline.json)

## What can I use today?

Start with the [source example](../README.md#run-the-example). A **CLOSED** result describes one fictional decision. It cannot approve a release or establish that the software saves work in practice.

| Question | Public status |
|---|---|
| Which design does the implementation reference? | The implemented reference remains **1.57**. |
| How far has the design comparison gone? | The public comparison now covers design **1.70.48** for the four EDGE examples below. |
| Can I use the old starter archive? | **No.** [Distribution is paused](../starter/README.md). Do not download or run it. |
| Does a passing replay qualify the software for operations? | **No.** Operational qualification and release approval require separate evidence and review. |

Package versions in the [component catalog](components.md) identify individual builds. The two design numbers above describe the scope of the [public baseline](../public-baseline.json).

## What did the 1.70.48 review cover?

The [EDGE gallery](../public_demo/edge/README.md) illustrates when a correction can close. Activity records the five CERPA steps in JSON. Structure links roles, sources and versions in the TTL world model. Governance uses Python rules called Physics to check scope and authority. These local pages illustrate that separation in JavaScript. They cannot grant authority, run a live process or issue an operational Coherence Index.

| Example | What the [offline checks](../tests/test_edge.py) exercise |
|---|---|
| Policy Fence | A passing unit check still requires source review and a separate approval. Changing the draft clears the previous decision. |
| Decision Memory Register | The original reasoning survives a correction. Removing the independent observation or retained lesson leaves a hold. |
| Coherence Operations | The 72 views span three cases, three operating states and eight steps. An expired grant, a failed inspection or missing proof prevents closure. |
| Genesis | Applying a restriction leaves its outcome open. A separate observation and a lesson can close that restriction. A changed observation reopens it. |

The review covers these public examples only. The scoring formula, starter hold, implementation reference and release authority remain unchanged. No private evaluation records are included.

## What did the 1.66 review cover?

The examples connect each design question to a test. The scoring formula, release status and decision authority are unchanged.

| Question | Public example | What the tests establish |
|---|---|---|
| Which report is current? | [Source corrections](loan-sources.md) | [Source checks](../tests/test_loan_sources.py) require independent confirmation of the corrected report. |
| Can two curators share the lamp? | [Joint review](loan-pair.md) | [Calendar checks](../tests/test_loan_pair.py) distinguish a shared opening from a staff budget. |
| What if a canceled request returns conflicting evidence? | [Reading the notes](loan-reading.md) | [Receipt checks](../tests/test_loan_reading.py) retain an objection received at completion. |
| Can work move without reducing its cost? | [Before submission](loan-preflight.md) | [Preflight checks](../tests/test_loan_preflight.py) keep the stock check and charge the same staff time even on hold. |

A matching replay shows that the recorded inputs reproduce the result. A claim of faster decisions needs a [paired comparison](paired-checks.md) with the same workload, cutoffs and staff budget. Operational use still requires separate review.

## What changed in the 1.58 review?

The **1.58** review clarifies how a drift warning affects a decision. The example now shows which receipts triggered the warning, including when verification failed. The scoring formula and the role of human authority stay the same.

| Status | Scope | What you can check |
|---|---|---|
| Implemented | Synthetic decision replay and separate CI8 demonstration | Inspect the [expected results](../README.md#read-the-replay) and [command tests](../tests/test_starter_cli.py). |
| Advisory | The pyTONNETZ displacement rule illustrated in the replay | [Advisory tests](../tests/test_advisory.py) cover returns to baseline, missing observations, repeated sources and invalid authority. |
| Deferred | Operational qualification | The demonstration uses declared inputs. A live decision requires separate authority and independent evidence. |
| Private | Evaluation records | The [example](../public_demo/episode.json) uses invented data. [Distribution remains paused](../starter/README.md). |

For the evidence required to close a decision or advance a release candidate, see [the two review paths](evidence.md).

## How to interpret a warning

In the [drift-and-return example](decision-replay.md#why-a-return-to-baseline-still-matters), receipt `r` shows two differences from the original claim. The next receipt returns to the original values. The advisory preserves that earlier finding.

| Evidence in the replay | Advisory signal | Result |
|---|---|---|
| Complete history within the threshold | False | CLOSED |
| Complete history with two differences at once | True | REVIEW |
| Same drift with the independent observation missing | True | HOLD |
| Case cannot be bound to the world model and no receipts exist | Unknown | HOLD |

The signal describes the receipts available so far. A held case may have only a partial history. An alert cannot approve a patch, execute it, reset the original reference, establish closure or change CI8. The rule runs inside the [public replay](../public_demo/replay.py) and needs no separate pyTONNETZ package.

For the rules on changing either design number or publishing new examples, see [public sync](../PUBLIC_SYNC.md).
