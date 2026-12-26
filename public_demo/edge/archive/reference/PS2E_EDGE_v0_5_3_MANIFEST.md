# PS²E — Poly Policy Semantic Similarity Engine · EDGE v0.5.3

## Design direction

This build preserves Claude's v0.5.2 semantic pipeline and safety work, embeds the production PS²E identity, and replaces the dark operations-console shell with a Bell Labs-inspired technical-paper system.

### Color logic

Claude's v0.5.2 CSS used July colors, but assigned Deep Slate Olive to the page and panels while the graph still contained older neon green, sky blue, navy, orange, and gray literals. The palette was therefore split between a dark July shell and a pre-July graph.

v0.5.3 uses the July Sanzo Wada set only:

- Cream Yellow `#FDBF68` and Turquoise Green `#B5DECC` are mixed into warm paper surfaces.
- Deep Slate Olive `#253122` is used as the thin near-black structural outline and primary text.
- Peacock Blue `#00939B` marks interaction, equivalence, and active focus.
- Pompeian Red `#AB2439` is reserved for contradiction, restriction, supersession, and review risk.

No gradients, glow effects, rounded glass cards, or dark base theme remain in the application layer.

## Graph redesign

The previous graph rendered the complete filtered network into a fixed force layout. That produced a hairball, overlapping labels, unstable placement, and no reliable way to orient around a policy unit.

v0.5.3 provides:

1. **Focus mode by default** — one policy unit plus direct incoming and outgoing relationships.
2. **Document Map** — one card per document and one aggregate edge per document pair. The 36 highest-priority pairs are shown; every underlying policy-unit relationship remains in the navigator.
3. Search by policy text, citation, or document.
4. Relationship and document filters.
5. Threshold filtering enabled by default.
6. Pan, wheel zoom, ± zoom, and Fit.
7. Explicit edge labels in Focus mode.
8. A relationship navigator beneath the canvas.
9. Click a policy unit to refocus; click a document to enter Focus mode on its highest-connected unit.
10. Aggregate document-pair inspection with relationship mix and links into exact sentence-level matches.

## Scope boundary

This visual and navigation build does not change the semantic baseline, complete the IndexedDB architecture, or clear the 12-document Army acceptance gate. Those limitations remain from v0.5.2.
