from flask import Blueprint, flash, g, redirect, render_template, request, session
from models.appointment_slot_model import (
    insert_appointment_slot_record,
    validate_appointment_slot_form,
)

stylist_bp = Blueprint("stylist", __name__)


def _is_authenticated():
    """Check if a user session or g.user is authenticated."""
    if getattr(g, "user", None) is not None:
        return True
    return any(
        session.get(k) is not None
        for k in ("user_id", "id", "user", "email", "user_email")
    )


def _get_role():
    """Return normalized current user role if present."""
    if getattr(g, "user", None) is not None:
        role = (
            g.user.get("role")
            if isinstance(g.user, dict)
            else getattr(g.user, "role", None)
        )
        if role:
            return str(role).strip().lower()

    for key in ("role", "user_role"):
        if session.get(key):
            return str(session.get(key)).strip().lower()

    user_obj = session.get("user")
    if isinstance(user_obj, dict) and user_obj.get("role"):
        return str(user_obj.get("role")).strip().lower()

    return None


def _guard_stylist():
    """Redirect unauthenticated visitors to /login and non-stylists to /customer/dashboard."""
    if not _is_authenticated():
        return redirect("/login")
    role = _get_role()
    if role and role != "stylist":
        return redirect("/customer/dashboard")
    return None


@stylist_bp.route("/stylist/appointment-slots", methods=["GET"])
def appointment_slots():
    guard = _guard_stylist()
    if guard:
        return guard

    return render_template(
        "stylist_appointment_slots.html",
        active_page="appointment_slots",
    )


@stylist_bp.route("/stylist/appointment-slots/add", methods=["GET", "POST"])
def add_appointment_slot():
    guard = _guard_stylist()
    if guard:
        return guard

    form_data = {
        "service_name": "",
        "slot_date": "",
        "slot_time": "",
        "status": "Active",
    }

    if request.method == "POST":
        form_data = {
            "service_name": (request.form.get("service_name") or "").strip(),
            "slot_date": (request.form.get("slot_date") or "").strip(),
            "slot_time": (request.form.get("slot_time") or "").strip(),
            "status": (request.form.get("status") or "").strip(),
        }

        errors = validate_appointment_slot_form(
            form_data["service_name"],
            form_data["slot_date"],
            form_data["slot_time"],
            form_data["status"],
        )

        if errors:
            for msg in errors:
                flash(msg, "error")
            return render_template(
                "stylist_add_appointment_slot.html",
                active_page="appointment_slots",
                form_data=form_data,
            )

        insert_appointment_slot_record(
            form_data["service_name"],
            form_data["slot_date"],
            form_data["slot_time"],
            form_data["status"],
        )
        flash("Appointment slot added successfully.", "success")
        return redirect("/stylist/appointment-slots")

    return render_template(
        "stylist_add_appointment_slot.html",
        active_page="appointment_slots",
        form_data=form_data,
    )