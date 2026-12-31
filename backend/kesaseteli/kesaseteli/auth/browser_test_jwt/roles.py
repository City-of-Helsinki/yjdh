"""Role definitions and deterministic user profiles for browser-test JWT auth."""

from dataclasses import dataclass
from enum import StrEnum


class BrowserTestRole(StrEnum):
    """Supported least-privilege roles accepted in browser-test JWT claims."""

    HANDLER = "handler"
    APPROVER = "approver"
    NON_STAFF = "non_staff"


@dataclass(frozen=True)
class RoleUserDefaults:
    """Deterministic Django user attributes provisioned for a browser-test role."""

    username: str
    first_name: str
    last_name: str
    is_staff: bool


ROLE_USER_DEFAULTS: dict[BrowserTestRole, RoleUserDefaults] = {
    BrowserTestRole.HANDLER: RoleUserDefaults(
        username="e2e_handler",
        first_name="E2E",
        last_name="Handler",
        is_staff=True,
    ),
    BrowserTestRole.APPROVER: RoleUserDefaults(
        username="e2e_approver",
        first_name="E2E",
        last_name="Approver",
        is_staff=True,
    ),
    BrowserTestRole.NON_STAFF: RoleUserDefaults(
        username="e2e_non_staff",
        first_name="E2E",
        last_name="NonStaff",
        is_staff=False,
    ),
}
