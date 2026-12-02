from functools import wraps
from flask import redirect, session, url_for


def is_logged_in() -> bool:
    """Return True when a user_id is present in the session."""
    return "user_id" in session and session["user_id"] is not None


def current_role() -> str | None:
    """Return the normalized lowercase role from session, if present."""
    role = session.get("role")
    return role.strip().lower() if isinstance(role, str) else None


def is_stylist() -> bool:
    """Return True when the logged-in user has the stylist role."""
    return is_logged_in() and current_role() == "stylist"


def is_customer() -> bool:
    """Return True when the logged-in user has the customer role."""
    return is_logged_in() and current_role() == "customer"


def stylist_required(view_func):
    """Allow only Stylists; redirect unauthenticated users to /login and Customers to their dashboard."""
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not is_logged_in():
            return redirect("/login")
        if not is_stylist():
            return redirect("/customer/dashboard")
        return view_func(*args, **kwargs)

    return wrapped_view


def customer_required(view_func):
    """Allow only Customers; redirect unauthenticated users to /login and Stylists to their dashboard."""
    @wraps(view_func)
    def wrapped_view(*args, **kwargs):
        if not is_logged_in():
            return redirect("/login")
        if not is_customer():
            return redirect("/stylist/dashboard")
        return view_func(*args, **kwargs)

    return wrapped_view