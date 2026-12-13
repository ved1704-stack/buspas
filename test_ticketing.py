import unittest
from ticketing import TicketingSystem


class TestTicketingSystem(unittest.TestCase):
    def setUp(self):
        self.sys = TicketingSystem()
        self.sys.add_bus("EXP-1", total_seats=4, base_fare=100.0)

    def test_seat_numbering_and_basic_booking(self):
        b = self.sys.book_ticket("EXP-1", "Alice", 2)
        self.assertEqual(b.status, "CONFIRMED")
        self.assertEqual(b.seats, [1, 2])
        self.assertEqual(b.fare, 200.0)

    def test_invalid_seat_count_raises(self):
        with self.assertRaises(ValueError):
            self.sys.book_ticket("EXP-1", "Alice", 0)
        with self.assertRaises(ValueError):
            self.sys.book_ticket("EXP-1", "Alice", -2)

    def test_surge_triggers_at_exact_50_percent(self):
        self.sys.book_ticket("EXP-1", "Alice", 2)  # 2/4 = 50%
        b = self.sys.book_ticket("EXP-1", "Bob", 1)
        self.assertEqual(b.seats, [3])
        self.assertEqual(b.fare, 120.0)

    def test_senior_discount_applied_after_surge_for_all_seats(self):
        self.sys.book_ticket("EXP-1", "Alice", 2)  # 50% occupied
        b = self.sys.book_ticket("EXP-1", "Senior", 2, is_senior=True)
        # Base 200 -> Surge +20% = 240 -> Senior -15% = 204.0
        self.assertEqual(b.fare, 204.0)

    def test_multi_seat_fails_when_insufficient(self):
        self.sys.book_ticket("EXP-1", "Alice", 3)
        with self.assertRaises(ValueError):
            self.sys.book_ticket("EXP-1", "Bob", 2)

    def test_waitlist_fifo_promotion_and_seat_isolation(self):
        self.sys.add_bus("MINI-1", total_seats=2, base_fare=100.0)
        b1 = self.sys.book_ticket("MINI-1", "A", 2)
        w1 = self.sys.book_ticket("MINI-1", "Wait1", 1)
        w2 = self.sys.book_ticket("MINI-1", "Wait2", 1)

        self.assertEqual(w1.status, "WAITLISTED")
        self.assertEqual(w2.status, "WAITLISTED")

        # Cancel b1 -> frees seats 1 and 2 -> Wait1 gets [1], Wait2 gets [2]
        self.sys.cancel_ticket(b1.booking_id, hours_before_departure=24)
        self.assertEqual(w1.status, "CONFIRMED")
        self.assertEqual(w1.seats, [1])
        self.assertEqual(w2.status, "CONFIRMED")
        self.assertEqual(w2.seats, [2])

    def test_refund_boundaries_and_waitlist_refund(self):
        b1 = self.sys.book_ticket("EXP-1", "A", 1)
        b2 = self.sys.book_ticket("EXP-1", "B", 1)
        b3 = self.sys.book_ticket("EXP-1", "C", 2)
        w1 = self.sys.book_ticket("EXP-1", "W", 1)

        # Waitlisted always gets 100% even at 1 hour before departure
        self.assertEqual(self.sys.cancel_ticket(w1.booking_id, hours_before_departure=1), w1.fare)
        # Exact 24h boundary -> 100%
        self.assertEqual(self.sys.cancel_ticket(b1.booking_id, hours_before_departure=24), 100.0)
        # Exact 6h boundary -> 50%
        self.assertEqual(self.sys.cancel_ticket(b2.booking_id, hours_before_departure=6), 50.0)
        # Under 6h -> 0%
        self.assertEqual(self.sys.cancel_ticket(b3.booking_id, hours_before_departure=5), 0.0)

    def test_double_cancellation_rejected(self):
        b1 = self.sys.book_ticket("EXP-1", "A", 1)
        self.sys.cancel_ticket(b1.booking_id, hours_before_departure=30)
        with self.assertRaises(ValueError):
            self.sys.cancel_ticket(b1.booking_id, hours_before_departure=30)

    def test_summary_and_net_revenue(self):
        b1 = self.sys.book_ticket("EXP-1", "A", 2)      # 200.0
        self.sys.book_ticket("EXP-1", "B", 1)           # 120.0 (surge)
        self.sys.cancel_ticket(b1.booking_id, 12)       # 100.0 refund

        summary = self.sys.get_bus_summary("EXP-1")
        self.assertEqual(summary["available_seats"], 3)
        self.assertEqual(summary["booked_count"], 1)
        self.assertEqual(summary["waitlist_count"], 0)
        self.assertEqual(summary["revenue"], 220.0)


if __name__ == "__main__":
    unittest.main()