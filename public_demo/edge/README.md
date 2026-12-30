# Deep Sigma EDGE gallery

**Who checked the fix?** Try four fictional museum cases. Each runs in your browser with JavaScript enabled. You play the roles. No server, account or Python setup is needed.

[Home](../../README.md) · [How the rules work](../../docs/decision-replay.md) · [Design scope](../../docs/design-status.md)

**Looking for a particular file?** [Browse every EDGE file on GitHub](FILES.md). Use Find in your browser to search original names and alternate filenames. Each link opens the corresponding file, including different builds that share a name.

## Choose a question

| Question | Open locally | Try this | What to look for |
|---|---|---|---|
| Can we act? | [Policy Fence](policy-fence.html) | Compare 82 inches with an 82-foot minimum. Choose **Try 25 metres**, check the source, approve and simulate Apply. | The change passes the length check. After Apply it stays on **HOLD** pending an observation. Editing any field clears the approval. |
| Why did we act? | [Decision Memory Register](decision-memory.html) | In **DC-001**, compare the dry trial and the wet season. Remove the independent observation or the lesson. | The expected gain was 10–12%. Admissions fell 22%. Only the independently checked correction can close. |
| Did the fix work? | [Coherence Operations](coherence-ops.html) | Choose **Independent match**, then **Remember** and **Keep the lesson**. Withdraw approval. | A work receipt alone leaves the case on **HOLD**. The complete record closes. Expired authority puts it back on hold. |
| What if evidence changes? | [Genesis](genesis.html) | Choose **Model version deprecated**. Review, draft, approve and apply. Compare the operator's account with the auditor's check. Verify and record a lesson. | Only the use restriction closes. The underlying science still needs a retest. Changing the observation reopens the case. |

## More tools and earlier builds

| Collection | What is inside |
|---|---|
| [Ontology Workbench](workbench.html) | Inspect an ontology and test constraints. |
| [NAT LAB](nat-lab.html) | Compare explanations and corrections in a simulation. |
| [MP Action Doctrine Canvas](doctrine-canvas.html) | Choose **Demo** to load 22 objects and 27 links. The [offline tests](../../tests/test_edge.py) check the selected patch and its target in the inspector, then zoom, fit and toggle the map. Voice controls are untested. |
| [Browse the archive by topic](archive/README.md) | Earlier versions, drafts, scenario files, fragments and supporting references, grouped by topic. |
| [Search locally](archive/index.html) | Open the archive index in your browser to search file names and filter by topic. |

The four guided cases above are the starting point. Archive files preserve earlier behavior and may differ from the current design. Their presence does not qualify them for operations.

## Open the gallery

GitHub shows HTML source. For the complete gallery, use a source checkout with `public_demo/edge` and all of its subfolders. Open [index.html](index.html) in a current browser. If you used the [small checkout](../../README.md#run-the-example), run `git sparse-checkout set --no-cone '/README.md' '/public_demo/'` in the repository root to include the archive. Keep the paths together so the gallery and return links work. The original root filenames now forward to the corresponding pages in this directory. Keep the directory structure intact when using an old bookmark.

For a quick tour, start with the two unit choices in **Policy Fence**. Then use **Coherence Operations** to see why a successful action and a verified effect need separate records.

## What stays local in the four guided demos?

- The examples use invented data and cannot change an external system. They illustrate the [three layers](../../docs/decision-replay.md) in JavaScript. The [Python replay](../replay.py) remains the executable reference for the catalog example.
- Policy Fence uses a temporary browser key to illustrate a signed approval. Anyone can play the curator. A browser without Ed25519 support keeps approval unavailable.
- Genesis keeps the current demonstration history in local storage when available. **Reset demo** clears it. The other three pages keep their changes in memory.
- The [browser tests](../../tests/test_edge.py) exercise local navigation, mobile widths, evidence withdrawal and the closure rules. Passing a demo grants no real authority and produces no operational score.

[Starter distribution remains paused.](../../starter/README.md)
