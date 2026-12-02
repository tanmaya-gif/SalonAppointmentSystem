from datetime import datetime
from sqlalchemy import text

VALID_SLOT_STATUSES = ("Active", "Inactive")


def _get_db():
    """Resolve the Flask-SQLAlchemy db instance lazily to avoid circular imports."""
    for module_name in ("extensions", "db", "database", "app"):
        try:
            mod = __import__(module_name, fromlist=["db"])
            if hasattr(mod, "db"):
                return getattr(mod, "db")
        except Exception:
            continue
    raise ImportError("Could not resolve SQLAlchemy 'db' instance.")


def validate_appointment_slot_form(service_name, slot_date, slot_time, status):
    """Validate appointment slot fields and return a list of error messages."""
    errors = []

    clean_service = (service_name or "").strip()
    clean_date = (str(slot_date) if slot_date is not None else "").strip()
    clean_time = (str(slot_time) if slot_time is not None else "").strip()
    clean_status = (status or "").strip()

    if not clean_service:
        errors.append("Service name is required.")

    if not clean_date:
        errors.append("Slot date is required.")
    else:
        try:
            datetime.strptime(clean_date, "%Y-%m-%d")
        except ValueError:
            errors.append("Please enter a valid slot date.")

    if not clean_time:
        errors.append("Slot time is required.")
    else:
        parsed = False
        for fmt in ("%H:%M:%S", "%H:%M"):
            try:
                datetime.strptime(clean_time, fmt)
                parsed = True
                break
            except ValueError:
                continue
        if not parsed:
            errors.append("Please enter a valid slot time.")

    if not clean_status:
        errors.append("Status is required.")
    elif clean_status not in VALID_SLOT_STATUSES:
        errors.append("Please select a valid status.")

    return errors


def insert_appointment_slot_record(service_name, slot_date, slot_time, status):
    """Insert a new appointment slot record into appointment_slots."""
    db = _get_db()

    clean_service = (service_name or "").strip()
    clean_date = (str(slot_date) if slot_date is not None else "").strip()
    clean_time = (str(slot_time) if slot_time is not None else "").strip()
    clean_status = (status or "").strip()

    if len(clean_time) == 5:
        clean_time = f"{clean_time}:00"

    query = text("""
        INSERT INTO appointment_slots (service_name, slot_date, slot_time, status)
        VALUES (:service_name, :slot_date, :slot_time, :status)
    """)

    try:
        result = db.session.execute(
            query,
            {
                "service_name": clean_service,
                "slot_date": clean_date,
                "slot_time": clean_time,
                "status": clean_status,
            },
        )
        db.session.commit()
        return result.lastrowid
    except Exception:
        db.session.rollback()
        raise