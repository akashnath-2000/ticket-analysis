import unittest

from tickets import RECURRING, RESOLUTION, create_database, load


def row(ticket_id, closed="2026-01-05 11:00"):
    return {"id": ticket_id, "team": "Apps", "category": "Login",
            "opened": "2026-01-05 09:00", "closed": closed}


class TicketTest(unittest.TestCase):
    def setUp(self):
        self.db = create_database()

    def tearDown(self):
        self.db.close()

    def test_reports(self):
        self.assertEqual(load(self.db, [row("1"), row("2")]), [])
        self.assertEqual(self.db.execute(RECURRING).fetchall(), [("login", 2)])
        self.assertEqual(self.db.execute(RESOLUTION).fetchall(), [("Apps", 2.0)])

    def test_invalid_and_duplicate_rows_are_skipped(self):
        rows = [row("1"), row("1"), row("2", "2026-01-04 09:00"), row("x")]
        self.assertEqual([n for n, _ in load(self.db, rows)], [3, 4, 5])


if __name__ == "__main__":
    unittest.main()
