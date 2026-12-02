
from app.db.database import (
    get_leave_balance,
    list_leave_requests,
    get_team_leave,
    get_regional_leave,
)

from app.tools.leave_tools import (
    apply_leave,
    cancel_leave,
)


# --------------------------------------------------
# 1. OpenAI Function Tool Schemas
# --------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "get_leave_balance",
            "description": "Get the authenticated employee's leave balance.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            },
            "strict": True,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "list_leave_requests",
            "description": "List the authenticated employee's own leave requests.",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            },
            "strict": True,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_team_leave",
            "description": (
                "Managers can view their direct team's leave requests. "
                "HR can view leave requests in their own region."
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "required": [],
                "additionalProperties": False,
            },
            "strict": True,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "apply_leave",
            "description": (
                "Prepare a leave application. This creates a pending action "
                "and does not submit the leave until the employee confirms."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "leave_type": {
                        "type": "string",
                        "enum": ["annual", "sick"],
                    },
                    "start_date": {
                        "type": "string",
                        "description": "Leave start date in YYYY-MM-DD format.",
                    },
                    "end_date": {
                        "type": "string",
                        "description": "Leave end date in YYYY-MM-DD format.",
                    },
                },
                "required": ["leave_type", "start_date", "end_date"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_leave",
            "description": (
                "Prepare a leave cancellation. This creates a pending "
                "cancellation and does not cancel the request until the "
                "employee confirms."
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "request_id": {
                        "type": "string",
                        "description": "The employee's leave request ID.",
                    }
                },
                "required": ["request_id"],
                "additionalProperties": False,
            },
            "strict": True,
        },
    },
]


# --------------------------------------------------
# 2. Secure Tool Execution
# --------------------------------------------------

def execute_tool(tool_name: str, arguments: dict, employee: dict):

    # Always derive identity from authenticated employee.
    employee_id = employee["employee_id"]
    role = employee["role"]
    region = employee["region"]

    # Tool 1: Employee's own leave balance
    if tool_name == "get_leave_balance":
        return get_leave_balance(employee_id)

    # Tool 2: Employee's own leave requests
    elif tool_name == "list_leave_requests":
        return list_leave_requests(employee_id)

    # Tool 3: Manager team / HR regional leave
    elif tool_name == "get_team_leave":

        if role == "manager":
            return get_team_leave(employee_id)

        elif role == "hr":
            return get_regional_leave(region)

        else:
            raise PermissionError(
                "Only managers and HR can view team leave."
            )

    # Tool 4: Prepare leave application
    elif tool_name == "apply_leave":

        if role not in ["employee", "manager", "hr"]:
            raise PermissionError("Unauthorized leave application.")

        return apply_leave(
            employee_id=employee_id,
            leave_type=arguments["leave_type"],
            start_date=arguments["start_date"],
            end_date=arguments["end_date"],
        )

    # Tool 5: Prepare leave cancellation
    elif tool_name == "cancel_leave":

        if role not in ["employee", "manager", "hr"]:
            raise PermissionError("Unauthorized leave cancellation.")

        return cancel_leave(
            employee_id=employee_id,
            request_id=arguments["request_id"],
        )

    else:
        raise ValueError(f"Unknown tool: {tool_name}")
