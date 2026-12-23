"""Create the schema and initial demo records once."""

from datetime import date, timedelta

from flask import Flask

from . import configure_database, db
from .models import Booking, Guest, Room


def init_database(url=None):
    app = Flask(__name__)
    configure_database(app, url)
    with app.app_context():
        db.create_all()
        if db.session.get(Room, "101") is None:
            db.session.add_all([
                Room(room_number="101", room_type="Standard", price_per_night="1200.00", max_guests=2),
                Room(room_number="202", room_type="Deluxe", price_per_night="1800.00", max_guests=3),
                Room(room_number="303", room_type="Family", price_per_night="2600.00", max_guests=4),
            ])
            guest = Guest(guest_name="Demo Guest", contact_info="demo@example.com")
            db.session.add(guest)
            db.session.flush()
            start = date.today() + timedelta(days=7)
            db.session.add(Booking(
                guest_id=guest.guest_id, room_number="101",
                check_in_date=start, check_out_date=start + timedelta(days=2),
                total_price="2400.00",
            ))
            db.session.commit()


if __name__ == "__main__":
    init_database()
    print("Database ready")
