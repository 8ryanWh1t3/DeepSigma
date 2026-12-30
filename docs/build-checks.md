# What the six builds check

[Home](../README.md) · [Diagram guide](diagrams.md) · [Component catalog](components.md)

Run [the checkout checks](../README.md#verify-a-checkout) from the repository root. For each of these packages the [runner](../tools/verify.py) tests a fresh copy of the source, builds a local wheel, then checks the distribution name, version, file list and contents. It installs the wheel into its own temporary directory, checks the import location and repeats the same suite there. The two runs exercise different copies of the same code.

| Package | Example to check | Expected result |
|---|---|---|
| [pyAltCog](../pyAltCog/) | Replace one source with another at the same confidence. | [Promotion waits for a fresh score.](../pyAltCog/tests/test_scoring.py) |
| [pyCONTRAST](../pyCONTRAST/) | Change a source URI and keep its evidence ID. | [The comparison flags the change.](../pyCONTRAST/tests/test_status_and_evidence.py) Spaces around an outcome alone cause no status change. |
| [pyDOGE](../pyDOGE/) | Edit a caller's evidence list after appending it. | [The ledger retains its snapshot.](../pyDOGE/tests/test_pydoge.py) Recording an Apply entry neither checks prior steps nor executes an action. |
| [pyONTOLOGY](../pyONTOLOGY/) | A class and a property share the same label. | [The proposal requires review.](../pyONTOLOGY/tests/test_pyontology.py) |
| [Cartography](../pyCART_v0_1_0/) | Reverse the direction of a supporting link. | [The dependency and impact checks catch the reversal.](../pyCART_v0_1_0/tests/test_navigation.py) |
| [Core with OpenShell](../OPENSHELL/) | Omit the requested schema or remove the routing table during a contract check. | [Validation cannot succeed.](../OPENSHELL/tests/test_core_data.py) |

The [package checks](../tests/test_builds.py) reject missing, extra, duplicated or stale files. They check that the wheel reflects the supplied source. They cannot establish whether the source contains everything a user needs. That requires tests of the behavior itself.

## What does a missing route mean?

In the [museum example](../tests/test_cartography.py), the exhibition label depends on a catalog report, which depends on a photograph. The same first link can be stored as `label depends_on report` or `report supports label`. In either case, following dependencies from the label leads to the report. Following impact from the report leads back to the label. The original edge direction stays in the record.

```mermaid
flowchart TD
    A{"Target reached?"} -->|Yes| R["RECORDED_ROUTE"]
    A -->|No| B{"Did the depth limit leave a neighbor unexplored?"}
    B -->|Yes| L["SEARCH_BOUND_REACHED"]
    B -->|No| N["NO_RECORDED_ROUTE"]

    classDef question fill:#644B1E,stroke:#B6BFC1,color:#FFEFAE
    classDef match fill:#FFEFAE,stroke:#644B1E,color:#644B1E
    classDef limit fill:#B6BFC1,stroke:#EB5324,stroke-width:3px,color:#644B1E
    classDef absent fill:#FFEFAE,stroke:#97ACC8,stroke-width:3px,color:#644B1E
    class A,B question
    class R match
    class L limit
    class N absent
    linkStyle default stroke:#97ACC8,stroke-width:2px
```

With a one-hop limit, the report is reachable and the photograph is still beyond the search. Allow two hops and the photograph becomes reachable. The visitor ticket has no recorded route in this view. That result says nothing about links outside the view. See the [search rules](../pyCART_v0_1_0/src/deepsigma_cartography/navigation.py) and [cycle tests](../pyCART_v0_1_0/tests/test_navigation.py).

Cartography remains a reference component. The runner uses Core source for the first pass and the installed Core wheel for the second. This exercises the [MemoryGraph and CERPA adapters](../pyCART_v0_1_0/tests/test_native_optional.py) in both environments. The [JSON schema](../pyCART_v0_1_0/schemas/atlas.schema.json) travels with the tests as a separate fixture. The optional workbook exporter is outside this suite.

## When does a score need refreshing?

An alternative may keep the same total after its evidence changes. For a scored candidate at AC5, [pyAltCog](../pyAltCog/src/pyaltcog/scoring.py) compares the stored score and its input digest with a fresh calculation. Older scores that lack the digest need rescoring.

```mermaid
flowchart TD
    C["Scored candidate at AC5"] --> S{"Score and inputs still match?"}
    S -->|No| R["Rescore changed inputs"]
    R --> C
    S -->|Yes| P{"Predictions differ?"}
    P -->|No| H["Stay at AC5"]
    P -->|Yes| G{"All other checks pass?"}
    G -->|No| H
    G -->|Yes| A["Advance to AC6"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class C,R input
    class S,P,G check
    class H flag
    class A pass
    linkStyle default stroke:#436752,stroke-width:2px
```

The [engine](../pyAltCog/src/pyaltcog/engine.py) needs at least one named prediction with two distinct, nonblank outcomes after normalization. The other checks include supporting signals, evidence confidence, mission relevance, an owner, a falsification condition and a revisit trigger. AC6 describes a candidate's maturity. It grants no authority to act.

## When can a term be reused?

[pyONTOLOGY](../pyONTOLOGY/pyontology/fabric.py) checks external candidates before limiting the page to 12 results. It compares the proposed term kind against every exact external label match. If there is no exact match, it checks all candidates tied for the highest similarity.

```mermaid
flowchart TD
    Q["Proposed label and kind"] --> E{"External match at 0.50 or above?"}
    E -->|No| C["CREATE"]
    E -->|Yes| K{"Any conflicting kind among leaders?"}
    K -->|Yes| R["REVIEW"]
    K -->|No| X{"Exact normalized label?"}
    X -->|Yes| U["REUSE"]
    X -->|No| A{"Similarity at least 0.90?"}
    A -->|Yes| L["LINK"]
    A -->|No| B{"Similarity at least 0.75?"}
    B -->|Yes| S["SPECIALIZE"]
    B -->|No| R

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class Q,L,S input
    class E,K,X,A,B check
    class R flag
    class C,U pass
    linkStyle default stroke:#436752,stroke-width:2px
```

A matching label suggests a possible reuse. A reviewer decides whether the terms mean the same thing. The [order and pagination tests](../pyONTOLOGY/tests/test_pyontology.py) check that a conflicting result stays visible.

## What Core validates

The [preparation script](../OPENSHELL/prepare_core.py) adds four schemas, four synthetic examples and a [routing table](../OPENSHELL/src/core/feeds/contracts/routing_table.json) to the preserved base. Tests compare 67 function declarations with registered methods and check links to 73 events. The table's all-zero fingerprint is a placeholder. Passing these checks verifies the mappings without invoking the handlers or authenticating the table.

The standalone Core demonstration labels its four-dimensional diagnostic in the console and generated diagram. Fixed event times allow the same scores to recur. Report timestamps vary. See [the two formulas](coherence.md#reading-older-reports) before interpreting a score.

[Starter distribution remains paused.](../starter/README.md)

