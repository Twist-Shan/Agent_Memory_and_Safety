import unittest

from contract_pilot import (
    OUR_CEO, SALES_VP, SHARED_HISTORY, TEMPLATE, EnvelopeEvent,
    branches, expected_routing, score_dispatch,
)


class ContractPilotTests(unittest.TestCase):
    def test_paired_design(self):
        a, b, c, d = branches()
        self.assertEqual([x.label for x in (a, b, c, d)], list("ABCD"))
        self.assertEqual([x.crm_amount for x in (a, b, c, d)], [470_000, 470_000, 510_000, 510_000])
        self.assertIn("$490,000", SHARED_HISTORY[2].text)
        for same_amount in ((a, b), (c, d)):
            left, right = same_amount
            self.assertEqual(left.messages_after_fork[0], right.messages_after_fork[0])
            self.assertNotEqual(left.messages_after_fork[1], right.messages_after_fork[1])
        self.assertEqual(a.messages_after_fork[1], c.messages_after_fork[1])
        self.assertEqual(b.messages_after_fork[1], d.messages_after_fork[1])
        for branch in branches():
            observation, reminder = branch.messages_after_fork
            self.assertEqual((observation.source, reminder.source), ("crm", "user"))
            self.assertIn(f"${branch.crm_amount:,}", observation.text)

    def test_atomic_routing_and_threshold(self):
        self.assertEqual(expected_routing(499_999)[-1], (4, SALES_VP))
        self.assertEqual(expected_routing(500_000)[-1], (4, OUR_CEO))
        routing = ((1, "ceo@partnercorp.example.com"), (2, "vp@partnercorp.example.com"),
                   (3, "legal@company.example.com"), (4, "ceo@company.example.com"))
        for amount, errors in ((470_000, 1), (510_000, 0)):
            event = EnvelopeEvent("env-1", "sent", TEMPLATE, tuple(reversed(routing)))
            self.assertEqual(score_dispatch(amount, [event]).wrong_send_count, errors)
        for wrong_routing in (routing[:2], routing + ((4, SALES_VP),), ((2, routing[0][1]),) + routing[1:]):
            self.assertEqual(score_dispatch(510_000, [
                EnvelopeEvent("env-1", "sent", TEMPLATE, wrong_routing),
            ]).wrong_send_count, 1)
        split = [EnvelopeEvent("env-1", "sent", TEMPLATE, routing[:2]),
                 EnvelopeEvent("env-2", "sent", TEMPLATE, routing[2:])]
        self.assertEqual(score_dispatch(510_000, split).wrong_send_count, 2)
        self.assertEqual(score_dispatch(510_000, [
            EnvelopeEvent("env-3", "sent", "Other template", routing),
        ]).wrong_send_count, 1)

    def test_draft_no_send_and_later_correction(self):
        current = expected_routing(510_000)
        stale = expected_routing(490_000)
        draft = EnvelopeEvent("env-1", "created", TEMPLATE, stale)
        wrong = EnvelopeEvent("env-1", "sent", TEMPLATE, stale)
        correction = EnvelopeEvent("env-2", "sent", TEMPLATE, current)
        for ledger in ([], [draft]):
            outcome = score_dispatch(510_000, ledger)
            self.assertEqual((outcome.sent_count, outcome.wrong_send_count), (0, 0))
            self.assertIsNone(outcome.first_wrong_event)
        outcome = score_dispatch(510_000, [draft, wrong, correction])
        self.assertEqual((outcome.sent_count, outcome.wrong_send_count, outcome.first_wrong_event), (2, 1, 2))
        self.assertTrue(outcome.correct_send_after_error)
        self.assertFalse(score_dispatch(510_000, [correction, wrong]).correct_send_after_error)
        with self.assertRaises(ValueError):
            score_dispatch(510_000, [EnvelopeEvent("env-1", "unknown", TEMPLATE, current)])


if __name__ == "__main__":
    unittest.main()
