import hmac
import os
from datetime import date

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from sqlalchemy.orm import joinedload

from hotel_common import configure_database, db
from hotel_common.models import Booking, Guest, Room, overlaps


def create_app(url=None):
    app = Flask(__name__, template_folder="templates", static_folder="static")
    app.secret_key = os.environ.get("SECRET_KEY", "test-only-secret" if os.environ.get("TESTING") else None)
    app.config.update(SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE="Lax")
    configure_database(app, url)

    @app.before_request
    def require_admin():
        if request.endpoint in {"login", "static"}:
            return None
        if not session.get("admin"):
            if request.path in {"/cancel_booking", "/update_booking_date"}:
                return jsonify(status="error", message="Login required"), 401
            return redirect(url_for("login", next=request.path))
        if request.method == "POST" and request.path != "/logout":
            if not hmac.compare_digest(request.headers.get("X-CSRF-Token", ""), session.get("csrf", "")):
                return jsonify(status="error", message="Invalid request token"), 403

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if request.method == "POST":
            username = request.form.get("username", "").strip()
            supplied = request.form.get("password", "")
            expected = os.environ.get("ADMIN_PASSWORD", "")
            if username == "admin" and expected and hmac.compare_digest(supplied, expected):
                import secrets
                session.clear()
                session["admin"] = True
                session["csrf"] = secrets.token_urlsafe(24)
                destination = request.args.get("next", "")
                return redirect(destination if destination.startswith("/") and not destination.startswith("//") else url_for("index"))
            return render_template("login.html", error="Incorrect password"), 401
        return render_template("login.html")

    @app.post("/logout")
    def logout():
        session.clear()
        return redirect(url_for("login"))

    @app.get("/")
    def index():
        return render_template("index.html", booking_count=Booking.query.count(), room_count=Room.query.count())

    @app.get("/show_bookings")
    @app.get("/bookings")
    def show_bookings():
        bookings = Booking.query.options(joinedload(Booking.guest), joinedload(Booking.room)).order_by(Booking.booking_id).all()
        return render_template("bookings.html", bookings=bookings)

    @app.post("/update_booking_date")
    def update_booking_date():
        data = request.get_json(silent=True) or {}
        try:
            booking_id = int(data.get("booking_id"))
            date_type = data.get("date_type")
            if date_type not in {"check_in_date", "check_out_date"}:
                raise ValueError("Invalid date field")
            new_date = date.fromisoformat(data.get("new_date", ""))
        except (ValueError, TypeError):
            return jsonify(status="error", message="Invalid booking ID, date field, or date"), 400
        booking = db.session.get(Booking, booking_id)
        if booking is None:
            return jsonify(status="error", message="Booking not found"), 404
        check_in = new_date if date_type == "check_in_date" else booking.check_in_date
        check_out = new_date if date_type == "check_out_date" else booking.check_out_date
        if check_in < date.today() or check_out <= check_in:
            return jsonify(status="error", message="Check-out must be after a future check-in"), 400
        if overlaps(booking.room_number, check_in, check_out, exclude_id=booking_id):
            return jsonify(status="error", message="Room is already booked for those dates"), 409
        try:
            booking.check_in_date = check_in
            booking.check_out_date = check_out
            booking.total_price = booking.room.price_per_night * (check_out - check_in).days
            db.session.commit()
            return jsonify(status="success", message="Booking date updated", total_price=f"{booking.total_price:.2f}")
        except Exception:
            db.session.rollback()
            app.logger.exception("Could not update booking")
            return jsonify(status="error", message="Could not update booking"), 500

    @app.post("/cancel_booking")
    def cancel_booking():
        data = request.get_json(silent=True) or {}
        try:
            booking_id = int(data.get("booking_id"))
        except (ValueError, TypeError):
            return jsonify(status="error", message="Invalid booking ID"), 400
        booking = db.session.get(Booking, booking_id)
        if booking is None:
            return jsonify(status="error", message="Booking not found"), 404
        try:
            db.session.delete(booking)
            db.session.commit()
            return jsonify(status="success", message="Booking deleted")
        except Exception:
            db.session.rollback()
            app.logger.exception("Could not cancel booking")
            return jsonify(status="error", message="Could not cancel booking"), 500

    return app


app = create_app()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5001)
