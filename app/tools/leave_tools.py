
from datetime import date, datetime, timezone
from uuid import uuid4

from app.db.database import (
    get_leave_balance,
    get_db_connection,
    create_pending_leave_actions_table
)


# ==========================================
# CREATE PENDING CANCELLATION TABLE
# ==========================================

def create_pending_cancellations_table():
    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pending_leave_cancellations (
                confirmation_id TEXT PRIMARY KEY,
                employee_id TEXT NOT NULL,
                request_id TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


# ==========================================
# 1. PREPARE LEAVE REQUEST
# ==========================================

def prepare_leave_request(
    employee_id: str,
    leave_type: str,
    start_date: str,
    end_date: str
):
    allowed_leave_types = ["annual", "sick"]

    if leave_type not in allowed_leave_types:
        raise ValueError("Invalid leave type")

    try:
        start = date.fromisoformat(start_date)
        end = date.fromisoformat(end_date)
    except ValueError:
        raise ValueError("Dates must use YYYY-MM-DD format")

    if end < start:
        raise ValueError("End date cannot be before start date")

    if start < date.today():
        raise ValueError("Leave cannot start in the past")

    working_days = sum(
        1
        for day_number in range((end - start).days + 1)
        if date.fromordinal(
            start.toordinal() + day_number
        ).weekday() < 5
    )

    if working_days == 0:
        raise ValueError("Selected dates contain no working days")

    balances = get_leave_balance(employee_id)

    available_balance = next(
        (
            balance["balance_days"]
            for balance in balances
            if balance["leave_type"] == leave_type
        ),
        0
    )

    if working_days > available_balance:
        raise ValueError(
            f"Insufficient {leave_type} leave balance. "
            f"Available: {available_balance}, "
            f"Requested: {working_days}"
        )

    confirmation_id = str(uuid4())

    create_pending_leave_actions_table()

    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT INTO pending_leave_actions (
                confirmation_id,
                employee_id,
                leave_type,
                start_date,
                end_date,
                working_days,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                confirmation_id,
                employee_id,
                leave_type,
                start_date,
                end_date,
                working_days,
                "awaiting_confirmation",
                datetime.now(timezone.utc).isoformat()
            )
        )

    return {
        "confirmation_id": confirmation_id,
        "employee_id": employee_id,
        "leave_type": leave_type,
        "start_date": start_date,
        "end_date": end_date,
        "working_days": working_days,
        "available_balance": available_balance,
        "status": "awaiting_confirmation",
        "message": "Please confirm before submitting this leave request."
    }


# ==========================================
# 2. APPLY LEAVE - MANDATORY TOOL NAME
# ==========================================

def apply_leave(
    employee_id: str,
    leave_type: str,
    start_date: str,
    end_date: str
):
    return prepare_leave_request(
        employee_id=employee_id,
        leave_type=leave_type,
        start_date=start_date,
        end_date=end_date
    )


# ==========================================
# 3. CONFIRM LEAVE REQUEST
# ==========================================

def confirm_leave_request(
    employee_id: str,
    confirmation_id: str,
    confirmed: bool
):
    if confirmed is not True:
        raise ValueError(
            "Explicit employee confirmation is required."
        )

    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        pending = conn.execute(
            """
            SELECT *
            FROM pending_leave_actions
            WHERE confirmation_id = ?
              AND employee_id = ?
            """,
            (confirmation_id, employee_id)
        ).fetchone()

        if pending is None:
            raise ValueError(
                "Pending leave request not found for this employee."
            )

        if pending["status"] != "awaiting_confirmation":
            raise ValueError(
                "This leave request has already been processed."
            )

        balance_row = conn.execute(
            """
            SELECT balance_days
            FROM leave_balances
            WHERE employee_id = ?
              AND leave_type = ?
            """,
            (employee_id, pending["leave_type"])
        ).fetchone()

        available_balance = (
            balance_row["balance_days"]
            if balance_row else 0
        )

        if pending["working_days"] > available_balance:
            raise ValueError(
                "Insufficient leave balance at confirmation time."
            )

        request_id = str(uuid4())

        conn.execute(
            """
            INSERT INTO leave_requests (
                request_id,
                employee_id,
                leave_type,
                start_date,
                end_date,
                working_days,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                request_id,
                employee_id,
                pending["leave_type"],
                pending["start_date"],
                pending["end_date"],
                pending["working_days"],
                "pending",
                datetime.now(timezone.utc).isoformat()
            )
        )

        conn.execute(
            """
            UPDATE pending_leave_actions
            SET status = 'confirmed'
            WHERE confirmation_id = ?
              AND employee_id = ?
              AND status = 'awaiting_confirmation'
            """,
            (confirmation_id, employee_id)
        )

    return {
        "request_id": request_id,
        "confirmation_id": confirmation_id,
        "employee_id": employee_id,
        "status": "pending",
        "message": "Your leave request has been submitted successfully."
    }


# ==========================================
# 4. CANCEL LEAVE - PREPARE CANCELLATION
# ==========================================

def cancel_leave(
    employee_id: str,
    request_id: str
):
    create_pending_cancellations_table()

    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        leave_request = conn.execute(
            """
            SELECT request_id, employee_id, status
            FROM leave_requests
            WHERE request_id = ?
              AND employee_id = ?
            """,
            (request_id, employee_id)
        ).fetchone()

        if leave_request is None:
            raise ValueError(
                "Leave request not found for this employee."
            )

        if leave_request["status"] not in ["pending", "approved"]:
            raise ValueError(
                "This leave request cannot be cancelled."
            )

        confirmation_id = str(uuid4())

        conn.execute(
            """
            INSERT INTO pending_leave_cancellations (
                confirmation_id,
                employee_id,
                request_id,
                status,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                confirmation_id,
                employee_id,
                request_id,
                "awaiting_confirmation",
                datetime.now(timezone.utc).isoformat()
            )
        )

    return {
        "confirmation_id": confirmation_id,
        "request_id": request_id,
        "employee_id": employee_id,
        "status": "awaiting_confirmation",
        "message": "Please confirm before cancelling this leave request."
    }


# ==========================================
# 5. CONFIRM LEAVE CANCELLATION
# ==========================================

def confirm_cancel_leave(
    employee_id: str,
    confirmation_id: str,
    confirmed: bool
):
    if confirmed is not True:
        raise ValueError(
            "Explicit employee confirmation is required."
        )

    with get_db_connection() as conn:
        conn.execute("BEGIN IMMEDIATE")

        pending = conn.execute(
            """
            SELECT *
            FROM pending_leave_cancellations
            WHERE confirmation_id = ?
              AND employee_id = ?
            """,
            (confirmation_id, employee_id)
        ).fetchone()

        if pending is None:
            raise ValueError(
                "Pending cancellation not found for this employee."
            )

        if pending["status"] != "awaiting_confirmation":
            raise ValueError(
                "This cancellation has already been processed."
            )

        result = conn.execute(
            """
            UPDATE leave_requests
            SET status = 'cancelled'
            WHERE request_id = ?
              AND employee_id = ?
              AND status IN ('pending', 'approved')
            """,
            (pending["request_id"], employee_id)
        )

        if result.rowcount != 1:
            raise ValueError(
                "Leave request cannot be cancelled or was already changed."
            )

        conn.execute(
            """
            UPDATE pending_leave_cancellations
            SET status = 'confirmed'
            WHERE confirmation_id = ?
              AND employee_id = ?
              AND status = 'awaiting_confirmation'
            """,
            (confirmation_id, employee_id)
        )

    return {
        "request_id": pending["request_id"],
        "confirmation_id": confirmation_id,
        "employee_id": employee_id,
        "status": "cancelled",
        "message": "Your leave request has been cancelled successfully."
    }
