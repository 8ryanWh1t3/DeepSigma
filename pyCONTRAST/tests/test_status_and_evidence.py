"""Public catalog examples for status codes and source identity."""
from dataclasses import replace
import unittest

from deepsigma_contrast import (
    Assumption, ContrastEngine, Episode, EvidenceRef, Outcome,
    contrast_to_dsal, generate_pairs, to_cerpa_handoff,
)


def compare(left, right):
    return ContrastEngine().compare(prior_episode=left, current_episode=right)


class StatusAndEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.before = Episode("A", "Catalog", "Index restored", outcome=Outcome("OK"))
        self.after = replace(self.before, id="B")

    def test_padding_keeps_positive_pair_without_patch(self):
        padded = replace(self.after, outcome=Outcome(" \tOK\n"))
        snapshot = padded.to_dict()
        pair, = generate_pairs([self.before, padded])
        result = compare(self.before, padded)
        self.assertEqual(pair.relation, "POSITIVE")
        self.assertFalse(result.outcome_deltas)
        self.assertEqual(to_cerpa_handoff(result).patch["status"], "NO_PROPOSAL")
        self.assertEqual(padded.to_dict(), snapshot)

    def test_distinct_status_codes_remain_distinct(self):
        for status in ("ok", "FAILED"):
            with self.subTest(status=status):
                other = replace(self.after, outcome=Outcome(" " + status + " "))
                pair, = generate_pairs([self.before, other])
                self.assertEqual(pair.relation, "HARD_NEGATIVE")
                delta, = compare(self.before, other).outcome_deltas
                self.assertEqual((delta.kind, delta.prior, delta.current),
                                 ("OUTCOME_STATUS_CHANGED", "OK", status))

    def test_blank_and_absent_have_equal_coverage(self):
        missing = replace(self.before, outcome=None)
        empty = replace(self.after, outcome=Outcome(" \t"))
        pair, = generate_pairs([missing, empty])
        self.assertEqual(pair.relation, "UNLABELED")
        result = compare(missing, empty)
        self.assertFalse(result.outcome_deltas)
        self.assertEqual(result.structural_similarity, 1.0)
        self.assertEqual(result.confidence, compare(missing, missing).confidence)

    def test_blank_is_a_gap_in_either_direction(self):
        empty = replace(self.after, outcome=Outcome(" "))
        for left, right, expected in ((self.before, empty, "OUTCOME_MISSING"),
                                      (empty, self.before, "OUTCOME_ADDED")):
            with self.subTest(kind=expected):
                pair, = generate_pairs([left, right])
                self.assertEqual(pair.relation, "UNLABELED")
                delta, = compare(left, right).outcome_deltas
                self.assertEqual(delta.kind, expected)

    def test_blank_status_preserves_measurement_and_summary_changes(self):
        before = replace(self.before, outcome=Outcome(" "))
        after = replace(self.after, outcome=Outcome("", "Sampled", {"count": 0}))
        kinds = {d.kind for d in compare(before, after).outcome_deltas}
        self.assertEqual(kinds, {"OUTCOME_METRIC_ADDED", "OUTCOME_SUMMARY_CHANGED"})

    def test_whole_outcome_transition_is_a_single_delta(self):
        missing = replace(self.before, outcome=None)
        complete = replace(self.after, outcome=Outcome("OK", "Sampled", {"count": 1}))
        for left, right, expected in ((missing, complete, "OUTCOME_ADDED"),
                                      (complete, missing, "OUTCOME_MISSING")):
            with self.subTest(kind=expected):
                delta, = compare(left, right).outcome_deltas
                self.assertEqual(delta.kind, expected)

    def test_same_evidence_id_different_uri_is_material(self):
        for old, new in (("urn:a", "urn:b"), (None, "urn:b"), ("urn:a", None)):
            with self.subTest(old=old, new=new):
                before = replace(self.before, evidence=[EvidenceRef("E1", old)])
                after = replace(self.after, evidence=[EvidenceRef("E1", new)])
                result = compare(before, after)
                delta, = result.evidence_deltas
                self.assertEqual((delta.kind, delta.key, delta.prior, delta.current),
                                 ("EVIDENCE_URI_CHANGED", "E1", old, new))
                self.assertTrue(result.material_differences)
                self.assertEqual(to_cerpa_handoff(result).apply_status, "PENDING_AUTHORITY")
                self.assertFalse(contrast_to_dsal(result)["governance"]["applyPermitted"])

    def test_uri_delta_preserves_other_evidence_deltas(self):
        before = replace(self.before, evidence=[EvidenceRef("E1", "urn:a")])
        after = replace(self.after, evidence=[EvidenceRef("E1", "urn:b", 0.4, False)])
        self.assertFalse(compare(before, before).evidence_deltas)
        self.assertEqual({d.kind for d in compare(before, after).evidence_deltas},
                         {"EVIDENCE_URI_CHANGED", "EVIDENCE_STANCE_CHANGED", "EVIDENCE_WEIGHT_CHANGED"})

    def test_duplicate_identifiers_rejected_before_indexing(self):
        for field, values in (
            ("evidence", [EvidenceRef("E1", "urn:first"), EvidenceRef("E1", "urn:later")]),
            ("assumptions", [Assumption("X", "On time"), Assumption("X", "Late")]),
        ):
            ambiguous = replace(self.after, **{field: values})
            for left, right in ((self.before, ambiguous), (ambiguous, self.before)):
                with self.subTest(field=field, left=left.id):
                    with self.assertRaisesRegex(ValueError, "Duplicate .* ID"):
                        compare(left, right)
