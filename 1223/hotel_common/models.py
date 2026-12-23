from datetime import datetime, timezone

from . import db


class Guest(db.Model):
    __tablename__ = "guest"

    guest_id = db.Column(db.Integer, primary_key=True)
    guest_name = db.Column(db.String(255), nullable=False)
    contact_info = db.Column(db.String(255))


class Room(db.Model):
    __tablename__ = "room"

    room_number = db.Column(db.String(10), primary_key=True)
    room_type = db.Column(db.String(50), nullable=False)
    price_per_night = db.Column(db.Numeric(10, 2), nullable=False)
    max_guests = db.Column(db.Integer, nullable=False)


class Booking(db.Model):
    __tablename__ = "booking"

    booking_id = db.Column(db.Integer, primary_key=True)
    guest_id = db.Column(db.Integer, db.ForeignKey("guest.guest_id"), nullable=False)
    room_number = db.Column(db.String(10), db.ForeignKey("room.room_number"), nullable=False)
    check_in_date = db.Column(db.Date, nullable=False)
    check_out_date = db.Column(db.Date, nullable=False)
    total_price = db.Column(db.Numeric(10, 2), nullable=False)
    booking_date = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    guest = db.relationship("Guest", backref="bookings")
    room = db.relationship("Room", backref="bookings")


def overlaps(room_number, check_in, check_out, exclude_id=None):
    query = Booking.query.filter(
        Booking.room_number == room_number,
        Booking.check_in_date < check_out,
        Booking.check_out_date > check_in,
    )
    if exclude_id is not None:
        query = query.filter(Booking.booking_id != exclude_id)
    return db.session.query(query.exists()).scalar()
