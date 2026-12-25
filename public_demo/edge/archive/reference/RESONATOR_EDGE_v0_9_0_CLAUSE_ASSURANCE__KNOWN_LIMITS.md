# RESONATOR EDGE v0.9.0 — Known Limits

1. **Clause boundaries are deterministic projections.** They are generated from prescriptive sentences using punctuation, conjunction, and frame cues. They are not yet a complete legal-syntax parser.
2. **The underlying semantic engine remains v0.8.0.** v0.9.0 adds clause assurance and QA/QC without silently changing accepted sentence-level findings.
3. **Human review is intentionally incomplete.** The reference state contains no accepted clause QA decisions or gold labels.
4. **Compound clauses remain a review gate.** Ten source sentences project into multiple clauses and require SME confirmation.
5. **High-risk review remains open.** The QA/QC screen identifies clauses attached to high-risk findings that have no human decision.
6. **Some frames remain unresolved.** Four clauses have unresolved actions and fifteen have unresolved objects in the reference corpus.
7. **Context inheritance still needs adjudication.** A clause may inherit actor, scope, exception, or trigger from its paragraph; inherited fields are always flagged.
8. **OCR quality is source-dependent.** OCR-derived source text remains marked and should receive lower assurance than native text extraction.
9. **The Complete Workbook is large.** The 12-document reference export is approximately 23 MB because it preserves units, evidence, relationships, and knowledge-chain rows.
10. **Production acceptance requires a clause-level SME gold set.** Precision, recall, and retrieval coverage must be measured after adjudication.
