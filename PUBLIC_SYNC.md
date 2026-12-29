# Keeping the public repository current

The default branch is the published source reference. A green check on a proposed branch covers that commit only. Release approval is separate.

[Home](README.md) · [Repository map](docs/README.md) · [Workflow](.github/workflows/verify.yml)

## How an update reaches main

```mermaid
flowchart TD
    A["Accepted design change"] --> P{"Approved for public use?"}
    P -->|No or unclear| H["Keep private"]
    P -->|Yes| B["Update branch and tests"]
    B --> M["Review manifest and open PR"]
    M --> C{"Checks and review pass?"}
    C -->|No| B
    C -->|Yes| V["Merge and verify main"]

    classDef input fill:#A7D4E4,stroke:#34454C,color:#34454C
    classDef check fill:#34454C,stroke:#A2B0AD,color:#A7D4E4
    classDef flag fill:#D1B0A7,stroke:#34454C,color:#34454C
    classDef pass fill:#A2B0AD,stroke:#436752,color:#34454C
    class A,B,M input
    class P,C check
    class H flag
    class V pass
    linkStyle default stroke:#436752,stroke-width:2px
```

A maintainer decides when to merge. The workflow checks pull requests and pushes to main. It never merges, publishes packages or copies private project files.

## Public scope

The [baseline](public-baseline.json) records the [implemented and reviewed design versions](docs/design-status.md), active package versions and SHA-256 checksums of the selected public files. Checksums normalize CRLF to LF for text and use exact bytes for wheels, ZIP files and the teaching gallery images. The [inventory code](tools/public_sync.py) defines coverage. An unlisted project or historical artifact has no implied qualification.

The public example uses invented roles, times and evidence references. Keep private records, source data, documents, deployment details, credentials and machine paths out of commits, logs and PR descriptions. Publish purpose-built examples and approved source changes. Never mirror an entire workspace.

## Distribution hold

The [starter distribution](starter/README.md) is paused pending investigation. Keep the ZIP, download links and archive generation out of updates. Restoring distribution requires explicit maintainer clearance after review. A successful test run alone does not clear the hold.

## Catalog and diagram review

The [catalog](components.json) lists active components, references, candidates and historical builds. Update it when a component or its verification status changes. Run `python tools/component_catalog.py refresh` to regenerate the [guide](docs/components.md) and inspect the result.

Run `python tools/diagrams.py check` before refreshing the public baseline. If a diagram or its evidence changed, follow the [diagram review steps](docs/diagrams.md#keep-the-drawings-current). GitHub Actions parses Mermaid separately. Confirm the rendered result on the proposed branch and again on main.

## Change checklist

1. Compare the accepted design change with the public contract. Record the affected components and a reproducible test. Update the scope or reference design version in the inventory when applicable.
2. Start from the latest main commit. Keep the original distributions intact. Give changed source a distinct version and update its installation instructions.
3. Run `python tools/verify.py`. Check the resulting files and run `python tools/public_sync.py refresh` only after reviewing the changes. Inspect the manifest diff and run `python tools/public_sync.py check`.
4. Open or update one pull request for the change. Include the tested commit, compatibility impact, checks and any deferred validation. Require the **Verify Deep Sigma / verify** result before accepting the change.
5. Verify the resulting main commit and workflow outcome. Record the merged revision and any release digest in the originating change record. A failed run or a pending PR keeps the change open.

The repository workflow can verify consistency within this checkout. It cannot read an external design baseline. Comparison with newly approved changes must occur separately. If an integration cannot publish or the scope is unclear, report the gap to the maintainer and preserve the last accepted state.

