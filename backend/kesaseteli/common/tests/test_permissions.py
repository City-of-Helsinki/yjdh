from uuid import uuid4

import pytest
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser, Group
from django.test import override_settings, RequestFactory

from common.permissions import ApproverPermission, HandlerPermission
from common.tests.factories import YouthApplicationFactory
from shared.common.tests.factories import UserFactory


def _get_test_user_and_expected_handler_permission_tuples():
    """
    Get list of tuples with test user and expected
    HandlerPermission.has_user_permission(<test user>) values.
    """
    return [
        (AnonymousUser(), False),
        (None, False),
        (UserFactory.build(is_active=False, is_staff=False, is_superuser=False), False),
        (UserFactory.build(is_active=False, is_staff=False, is_superuser=True), False),
        (UserFactory.build(is_active=False, is_staff=True, is_superuser=False), False),
        (UserFactory.build(is_active=False, is_staff=True, is_superuser=True), False),
        (UserFactory.build(is_active=True, is_staff=False, is_superuser=False), False),
        (UserFactory.build(is_active=True, is_staff=False, is_superuser=True), True),
        (UserFactory.build(is_active=True, is_staff=True, is_superuser=False), True),
        (UserFactory.build(is_active=True, is_staff=True, is_superuser=True), True),
    ]


@pytest.mark.django_db
@pytest.mark.parametrize("mock_flag", [False, True])
def test_handler_permission_get_handler_users_queryset(settings, mock_flag):
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    old_user_count = get_user_model().objects.all().count()
    # Make sure the test users except AnonymousUser() and None are saved
    for test_user, _ in _get_test_user_and_expected_handler_permission_tuples():
        if test_user is not None and not isinstance(test_user, AnonymousUser):
            test_user.save()
    new_user_count = get_user_model().objects.all().count()
    assert new_user_count >= old_user_count + 8  # Minimum expected combinations
    handlers = HandlerPermission.get_handler_users_queryset()
    users = get_user_model().objects.all()
    for user in users:
        assert (user in handlers) == HandlerPermission.has_user_permission(user)


@pytest.mark.django_db
@pytest.mark.parametrize(
    "mock_flag,test_user",
    [
        (mock_flag, test_user)
        for mock_flag in [False, True]
        for test_user, _ in _get_test_user_and_expected_handler_permission_tuples()
    ],
)
def test_handler_permission_has_permission(settings, mock_flag, test_user):
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    request = RequestFactory().get("/")
    request.user = test_user
    assert HandlerPermission().has_permission(
        request, view=None
    ) == HandlerPermission.has_user_permission(request.user)


@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize(
    "test_user,expected_result", _get_test_user_and_expected_handler_permission_tuples()
)
def test_handler_permission_has_user_permission_without_mock_flag(
    test_user, expected_result
):
    assert HandlerPermission.has_user_permission(test_user) == expected_result


@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
@pytest.mark.parametrize(
    "test_user,expected_result", _get_test_user_and_expected_handler_permission_tuples()
)
def test_handler_permission_has_user_permission_with_mock_flag(
    test_user, expected_result
):
    assert HandlerPermission.has_user_permission(test_user) == expected_result


@pytest.mark.django_db
@pytest.mark.parametrize("mock_flag", [False, True])
def test_approver_permission_never_bypassed_by_mock_flag(settings, mock_flag):
    """Confirm ApproverPermission always requires a superuser or configured ADFS
    approver group membership and is never bypassed by NEXT_PUBLIC_MOCK_FLAG."""
    approver_group_uuid = str(uuid4())
    settings.NEXT_PUBLIC_MOCK_FLAG = mock_flag
    settings.ADFS_APPROVER_GROUP_UUIDS = [approver_group_uuid]

    regular_user = UserFactory(is_active=True, is_staff=False, is_superuser=False)
    staff_non_approver = UserFactory(is_active=True, is_staff=True, is_superuser=False)
    superuser = UserFactory(is_active=True, is_staff=False, is_superuser=True)
    group_approver = UserFactory(is_active=True, is_staff=True, is_superuser=False)
    group_approver.groups.add(Group.objects.create(name=f"adfs-{approver_group_uuid}"))

    assert ApproverPermission.has_user_permission(AnonymousUser()) is False
    assert ApproverPermission.has_user_permission(regular_user) is False
    assert ApproverPermission.has_user_permission(staff_non_approver) is False
    assert ApproverPermission.has_user_permission(superuser) is True
    assert ApproverPermission.has_user_permission(group_approver) is True


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
def test_youth_application_set_handler_rejects_empty_manual_handler_with_mock_flag():
    """Confirm manual handling always requires a non-null handler even when
    NEXT_PUBLIC_MOCK_FLAG is True, while automatic handling still permits None."""
    app = YouthApplicationFactory.build()

    with pytest.raises(ValueError, match="Forbidden empty handler"):
        app._set_handler(None, automatic_handling=False)

    app._set_handler(None, automatic_handling=True)
    assert app.handler is None
