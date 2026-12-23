"""Serve the booking site and its admin area from one web service."""

from werkzeug.middleware.dispatcher import DispatcherMiddleware

from hotel_backend.app import app as admin_app
from hotel_frontend.app import app as booking_app


app = DispatcherMiddleware(booking_app, {"/admin": admin_app})
