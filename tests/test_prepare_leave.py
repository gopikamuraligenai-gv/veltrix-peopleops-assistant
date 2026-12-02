
import pytest
from app.tools.leave_tools import prepare_leave_request


def test_prepare_leave_rejects_invalid_date_range():
    with pytest.raises(ValueError):
        prepare_leave_request(
            employee_id="E2004",
            leave_type="annual",
            start_date="2026-12-05",
            end_date="2026-12-01"
        )
