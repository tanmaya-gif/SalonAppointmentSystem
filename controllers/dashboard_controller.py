from flask import Blueprint, render_template
from controllers.auth_helpers import customer_required, stylist_required
from models.stylist_model import (
    get_recent_appointment_requests,
    get_stylist_dashboard_stats,
)

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/stylist/dashboard", methods=["GET"])
@stylist_required
def stylist_dashboard():
    stats = get_stylist_dashboard_stats()
    recent_requests = get_recent_appointment_requests(limit=5)
    return render_template(
        "stylist_dashboard.html",
        active_page="dashboard",
        stats=stats,
        recent_requests=recent_requests,
        total_slots=stats["total_slots"],
        available_slots=stats["available_slots"],
        pending_requests=stats["pending_requests"],
        active_appointments=stats["active_appointments"],
    )


@dashboard_bp.route("/customer/dashboard", methods=["GET"])
@customer_required
def customer_dashboard():
    return render_template("customer_dashboard.html", active_page="dashboard")