from datetime import date, datetime
from models.db_helpers import fetch_records


def _format_request_id(request_num) -> str:
    try:
        return f"APT-{int(request_num):03d}"
    except (TypeError, ValueError):
        return f"APT-{request_num}"


def _format_date_yyyymmdd(value) -> str:
    if value is None:
        return ""
    if isinstance(value, (datetime, date)):
        return value.strftime("%Y-%m-%d")
    text_val = str(value).strip()
    if len(text_val) >= 10 and text_val[4] == "-" and text_val[7] == "-":
        return text_val[:10]
    for fmt in ("%Y/%m/%d", "%d-%m-%Y", "%d/%m/%Y", "%b %d, %Y", "%B %d, %Y"):
        try:
            return datetime.strptime(text_val, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    return text_val


def _row_to_mapping(row) -> dict:
    if isinstance(row, dict):
        return row
    if hasattr(row, "_mapping"):
        return dict(row._mapping)
    return dict(row)


def _scalar_count(query: str, params: dict | None = None) -> int:
    rows = fetch_records(query, params or {})
    if not rows:
        return 0
    first = rows[0]
    if hasattr(first, "_mapping"):
        val = next(iter(first._mapping.values()), 0)
    elif isinstance(first, dict):
        val = next(iter(first.values()), 0)
    else:
        val = first[0]
    return int(val or 0)


def get_stylist_dashboard_stats() -> dict:
    """Return counts of total slots, available slots, pending requests, and active (Confirmed) appointments."""
    total_slots = _scalar_count("SELECT COUNT(*) AS cnt FROM appointment_slots")
    available_slots = _scalar_count(
        "SELECT COUNT(*) AS cnt FROM appointment_slots WHERE LOWER(TRIM(status)) = 'available'"
    )
    pending_requests = _scalar_count(
        "SELECT COUNT(*) AS cnt FROM appointment_requests WHERE LOWER(TRIM(status)) = 'pending'"
    )
    active_appointments = _scalar_count(
        "SELECT COUNT(*) AS cnt FROM appointment_requests WHERE LOWER(TRIM(status)) = 'confirmed'"
    )

    return {
        "total_slots": total_slots,
        "available_slots": available_slots,
        "pending_requests": pending_requests,
        "active_appointments": active_appointments,
    }


def get_recent_appointment_requests(limit: int = 5) -> list[dict]:
    """
    Return recent appointment requests joined with customer name and slot details,
    ordered by newest request_date first, then highest request id.
    """
    query = """
      SELECT
          ar.id AS id,
          users.name AS customer_name,
          appointment_slots.service_name AS service_name,
          appointment_slots.slot_date AS slot_date,
          ar.status AS status
      FROM appointment_requests AS ar
      JOIN users ON ar.customer_id = users.id
      JOIN appointment_slots ON ar.slot_id = appointment_slots.id
      ORDER BY ar.request_date DESC, ar.id DESC
      LIMIT :limit
        
    """

    rows = fetch_records(query, {"limit": int(limit)})
    results = []

    for row in rows or []:
        item = _row_to_mapping(row)
        raw_status = (item.get("status") or "").strip()
        normalized_status = raw_status.lower()
        status_class = normalized_status if normalized_status else "pending"
        status_label = raw_status.capitalize() if raw_status else "Pending"

        results.append(
            {
                "request_id": _format_request_id(item.get("id")),
                "customer_name": item.get("customer_name") or "",
                "service_name": item.get("service_name") or "",
                "appointment_date": _format_date_yyyymmdd(item.get("slot_date")),
                "status_label": status_label,
                "status_class": status_class,
            }
        )

    return results