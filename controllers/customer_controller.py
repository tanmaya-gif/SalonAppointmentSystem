from flask import Blueprint, render_template
from controllers.auth_helpers import customer_required

customer_bp = Blueprint("customer", __name__, url_prefix="/customer")


@customer_bp.route("/appointment-slots")
@customer_required
def appointment_slots():
    return render_template("customer_appointment_slots.html", active_page="appointment_slots")


@customer_bp.route("/appointments")
@customer_required
def appointments():
    return render_template("customer_appointments.html", active_page="appointments")


@customer_bp.route("/history")
@customer_required
def history():
    return render_template("customer_history.html", active_page="history")