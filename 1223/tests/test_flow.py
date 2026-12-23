import os
import tempfile
import unittest
from datetime import date, timedelta
from pathlib import Path

os.environ["TESTING"] = "1"
os.environ["SECRET_KEY"] = "test-secret"
os.environ["ADMIN_PASSWORD"] = "test-password"

from hotel_common.init_db import init_database
from hotel_frontend.app import create_app as create_frontend
from hotel_backend.app import create_app as create_backend


class BookingFlowTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        url = f"sqlite:///{Path(self.temp.name) / 'hotel.sqlite3'}"
        init_database(url)
        self.frontend = create_frontend(url).test_client()
        self.backend = create_backend(url).test_client()
        self.start = (date.today() + timedelta(days=20)).isoformat()
        self.end = (date.today() + timedelta(days=22)).isoformat()

    def tearDown(self):
        self.temp.cleanup()

    def login(self):
        response = self.backend.post("/login", data={"username": "admin", "password": "test-password"})
        self.assertEqual(response.status_code, 302)
        with self.backend.session_transaction() as session:
            return session["csrf"]

    def test_booking_update_and_cancel(self):
        self.assertEqual(self.frontend.get("/").status_code, 200)
        data = {
            "guest_name": "Alice", "contact_info": "alice@example.com",
            "room_number": "202", "guests": "2",
            "check_in_date": self.start, "check_out_date": self.end,
        }
        created = self.frontend.post("/book", data=data)
        self.assertEqual(created.status_code, 201)
        self.assertIn(b"Alice", created.data)
        self.assertEqual(self.backend.get("/bookings").status_code, 302)
        csrf = self.login()
        listing = self.backend.get("/bookings")
        self.assertIn(b"Alice", listing.data)
        self.assertIn(b"alice@example.com", listing.data)
        self.assertEqual(self.frontend.post("/book", data=data).status_code, 400)

        bad = self.backend.post("/update_booking_date", json={"booking_id": 2, "date_type": "check_out_date", "new_date": self.start}, headers={"X-CSRF-Token": csrf})
        self.assertEqual(bad.status_code, 400)
        new_end = (date.today() + timedelta(days=23)).isoformat()
        updated = self.backend.post("/update_booking_date", json={"booking_id": 2, "date_type": "check_out_date", "new_date": new_end}, headers={"X-CSRF-Token": csrf})
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json["total_price"], "5400.00")
        self.assertIn(new_end.encode(), self.backend.get("/bookings").data)
        cancelled = self.backend.post("/cancel_booking", json={"booking_id": 2}, headers={"X-CSRF-Token": csrf})
        self.assertEqual(cancelled.status_code, 200)
        self.assertNotIn(b"Alice", self.backend.get("/bookings").data)

    def test_admin_protection_and_validation(self):
        self.assertEqual(self.backend.post("/cancel_booking", json={"booking_id": 1}).status_code, 401)
        self.assertEqual(self.backend.post("/login", data={"username": "admin", "password": "wrong"}).status_code, 401)
        csrf = self.login()
        self.assertEqual(self.backend.post("/cancel_booking", json={"booking_id": 1}).status_code, 403)
        response = self.backend.post("/update_booking_date", json={"booking_id": 1, "date_type": "invalid", "new_date": self.end}, headers={"X-CSRF-Token": csrf})
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
