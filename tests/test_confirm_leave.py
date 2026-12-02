
import pytest

from app.tools.leave_tools import confirm_leave_request


def test_confirm_leave_requires_confirmation():

    with pytest.raises(
        ValueError,
        match="Explicit employee confirmation is required"
    ):
        confirm_leave_request(
            employee_id="E2004",
            confirmation_id="dummy-confirmation-id",
            confirmed=False
        )
