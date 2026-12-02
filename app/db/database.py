
import sqlite3
from pathlib import Path
from contextlib import contextmanager

# Project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Existing SQLite database path
DB_PATH = BASE_DIR / "data" / "veltrix.db"


@contextmanager
def get_db_connection():
    """
    Creates a SQLite connection.
    Commits successful operations and rolls back failures.
    Closes the connection after use.
    """

    if not DB_PATH.is_file():
        raise FileNotFoundError(
            f"Database file not found: {DB_PATH}"
        )

    connection = sqlite3.connect(
        str(DB_PATH),
        timeout=30
    )

    connection.row_factory = sqlite3.Row

    # Enable foreign key checks for this connection
    connection.execute("PRAGMA foreign_keys = ON")

    try:
        yield connection
        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def get_employee_by_id(employee_id: str):
    """
    Fetch employee details using employee ID.
    Returns employee details or None.
    """

    with get_db_connection() as conn:
        employee = conn.execute(
            """
            SELECT
                employee_id,
                full_name,
                email,
                region,
                join_date,
                level,
                role,
                manager_id
            FROM employees
            WHERE employee_id = ?
            """,
            (employee_id,)
        ).fetchone()

        if employee is None:
            return None

        return dict(employee)

def get_leave_balance(employee_id: str):
    """Get leave balances for one employee."""

    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT leave_type, balance_days
            FROM leave_balances
            WHERE employee_id = ?
            ORDER BY leave_type
            """,
            (employee_id,)
        ).fetchall()

        return [dict(row) for row in rows]


def list_leave_requests(employee_id: str):
    """Get leave request history for one employee."""

    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                request_id,
                leave_type,
                start_date,
                end_date,
                working_days,
                status,
                created_at
            FROM leave_requests
            WHERE employee_id = ?
            ORDER BY created_at DESC
            """,
            (employee_id,)
        ).fetchall()

        return [dict(row) for row in rows]

def get_team_leave(manager_id: str):
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                lr.request_id,
                lr.employee_id,
                e.full_name,
                lr.leave_type,
                lr.start_date,
                lr.end_date,
                lr.working_days,
                lr.status
            FROM leave_requests lr
            JOIN employees e
                ON lr.employee_id = e.employee_id
            WHERE e.manager_id = ?
            ORDER BY lr.start_date
            """,
            (manager_id,)
        ).fetchall()

        return [dict(row) for row in rows]

def get_regional_leave(region: str):
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                lr.request_id,
                lr.employee_id,
                e.full_name,
                e.region,
                lr.leave_type,
                lr.start_date,
                lr.end_date,
                lr.working_days,
                lr.status
            FROM leave_requests lr
            JOIN employees e
                ON lr.employee_id = e.employee_id
            WHERE e.region = ?
            ORDER BY lr.start_date
            """,
            (region,)
        ).fetchall()

        return [dict(row) for row in rows]

def get_regional_leave(region: str):
    with get_db_connection() as conn:
        rows = conn.execute(
            """
            SELECT
                lr.request_id,
                lr.employee_id,
                e.full_name,
                e.region,
                lr.leave_type,
                lr.start_date,
                lr.end_date,
                lr.working_days,
                lr.status
            FROM leave_requests lr
            JOIN employees e
                ON lr.employee_id = e.employee_id
            WHERE e.region = ?
            ORDER BY lr.start_date
            """,
            (region,)
        ).fetchall()

        return [dict(row) for row in rows]

def create_pending_leave_actions_table():
    with get_db_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS pending_leave_actions (
                confirmation_id TEXT PRIMARY KEY,
                employee_id TEXT NOT NULL,
                leave_type TEXT NOT NULL,
                start_date TEXT NOT NULL,
                end_date TEXT NOT NULL,
                working_days INTEGER NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
