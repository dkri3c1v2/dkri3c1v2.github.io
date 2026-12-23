from datetime import date

from flask import Flask, render_template, request

from hotel_common import configure_database, db
from hotel_common.models import Booking, Guest, Room, overlaps


def create_app(url=None):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    configure_database(app, url)

    @app.get("/")
    def index():
        return render_template("index.html", rooms=Room.query.order_by(Room.room_number).all(), today=date.today().isoformat())

    @app.post("/book")
    def book():
        rooms = Room.query.order_by(Room.room_number).all()
        values = request.form
        try:
            guest_name = values.get("guest_name", "").strip()
            contact_info = values.get("contact_info", "").strip()
            room = db.session.get(Room, values.get("room_number", ""))
            check_in = date.fromisoformat(values.get("check_in_date", ""))
            check_out = date.fromisoformat(values.get("check_out_date", ""))
            guests = int(values.get("guests", "0"))
            if not guest_name or not contact_info:
                raise ValueError("Please enter your name and contact information.")
            if room is None:
                raise ValueError("Please choose an available room.")
            if check_in < date.today() or check_out <= check_in:
                raise ValueError("Choose valid dates with check-out after check-in.")
            if guests < 1 or guests > room.max_guests:
                raise ValueError(f"Room {room.room_number} allows at most {room.max_guests} guests.")
            if overlaps(room.room_number, check_in, check_out):
                raise ValueError("This room is already booked for those dates.")
            guest = Guest(guest_name=guest_name, contact_info=contact_info)
            db.session.add(guest)
            db.session.flush()
            booking = Booking(
                guest_id=guest.guest_id,
                room_number=room.room_number,
                check_in_date=check_in,
                check_out_date=check_out,
                total_price=room.price_per_night * (check_out - check_in).days,
            )
            db.session.add(booking)
            db.session.commit()
            return render_template("confirmation.html", booking=booking), 201
        except (ValueError, TypeError) as exc:
            db.session.rollback()
            return render_template("index.html", rooms=rooms, error=str(exc), values=values, today=date.today().isoformat()), 400

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
