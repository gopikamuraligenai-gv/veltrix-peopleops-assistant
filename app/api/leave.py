
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.api.dependencies import get_current_employee

from app.db.database import (
    get_leave_balance,
    list_leave_requests,
    get_team_leave,
    get_regional_leave,
)

from app.tools.leave_tools import (
    confirm_leave_request,
    confirm_cancel_leave,
)


# --------------------------------------------------
# Router Configuration
# --------------------------------------------------

router = APIRouter(
    prefix="/leave",
    tags=["Leave Management"],
)


# --------------------------------------------------
# Confirmation Request Schema
# --------------------------------------------------

class LeaveConfirmationRequest(BaseModel):
    confirmation_id: str = Field(min_length=1)
    confirmed: bool


# --------------------------------------------------
# 1. Employee Leave Balance
# --------------------------------------------------

@router.get("/balance")
def employee_leave_balance(
    employee: dict = Depends(get_current_employee),
):

    balances = get_leave_balance(
        employee["employee_id"]
    )

    return {
        "employee_id": employee["employee_id"],
        "leave_balances": balances,
    }


# --------------------------------------------------
# 2. Employee Leave Requests
# --------------------------------------------------

@router.get("/requests")
def employee_leave_requests(
    employee: dict = Depends(get_current_employee),
):

    requests = list_leave_requests(
        employee["employee_id"]
    )

    return {
        "employee_id": employee["employee_id"],
        "leave_requests": requests,
    }


# --------------------------------------------------
# 3. Manager and HR Team Leave Access
# --------------------------------------------------

@router.get("/team")
def team_leave(
    employee: dict = Depends(get_current_employee),
):

    role = employee["role"]

    if role == "manager":

        requests = get_team_leave(
            employee["employee_id"]
        )

        return {
            "access_type": "manager",
            "employee_id": employee["employee_id"],
            "team_leave_requests": requests,
        }

    elif role == "hr":

        requests = get_regional_leave(
            employee["region"]
        )

        return {
            "access_type": "regional_hr",
            "region": employee["region"],
            "team_leave_requests": requests,
        }

    else:

        raise HTTPException(
            status_code=403,
            detail="Only managers and HR can view team leave.",
        )


# --------------------------------------------------
# 4. Confirm Leave Application
# --------------------------------------------------

@router.post("/confirm-application")
def confirm_leave_application(
    request: LeaveConfirmationRequest,
    employee: dict = Depends(get_current_employee),
):

    try:

        result = confirm_leave_request(
            employee_id=employee["employee_id"],
            confirmation_id=request.confirmation_id,
            confirmed=request.confirmed,
        )

        return {
            "message": "Leave application confirmation processed.",
            "result": result,
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error),
        )


# --------------------------------------------------
# 5. Confirm Leave Cancellation
# --------------------------------------------------

@router.post("/confirm-cancellation")
def confirm_leave_cancellation(
    request: LeaveConfirmationRequest,
    employee: dict = Depends(get_current_employee),
):

    try:

        result = confirm_cancel_leave(
            employee_id=employee["employee_id"],
            confirmation_id=request.confirmation_id,
            confirmed=request.confirmed,
        )

        return {
            "message": "Leave cancellation confirmation processed.",
            "result": result,
        }

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error),
        )
