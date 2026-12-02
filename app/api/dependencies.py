
from fastapi import Header, HTTPException
from app.db.database import get_employee_by_id


def get_current_employee(
    x_employee_id: str | None = Header(
        default=None,
        alias="X-Employee-Id"
    )
):
    if not x_employee_id:
        raise HTTPException(
            status_code=401,
            detail="X-Employee-Id header is required"
        )

    employee = get_employee_by_id(x_employee_id)

    if employee is None:
        raise HTTPException(
            status_code=401,
            detail="Invalid employee ID"
        )

    return employee
