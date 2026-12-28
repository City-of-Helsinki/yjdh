import pytest
from django.test import override_settings
from django.urls import reverse
from rest_framework import status

from applications.enums import EmployerApplicationStatus
from common.tests.factories import CompanyFactory, EmployerApplicationFactory
from common.tests.utils import set_company_business_id_to_client
from handler_notes.enums import NoteType
from handler_notes.models import Note
from shared.common.tests.conftest import force_login_user
from shared.common.tests.factories import UserFactory


@pytest.fixture
def employer_setup():
    company = CompanyFactory()
    user = UserFactory()
    client = force_login_user(user)
    set_company_business_id_to_client(company, client)
    application = EmployerApplicationFactory(
        company=company, user=user, status=EmployerApplicationStatus.SUBMITTED
    )
    return client, application, user


def _send_url(application):
    return reverse("v1:handlernotes-send-message", kwargs={"pk": application.pk})


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_employer_can_send_message(employer_setup):
    client, application, user = employer_setup
    response = client.post(
        _send_url(application), {"content": "Hello handler"}, format="json"
    )

    assert response.status_code == status.HTTP_201_CREATED
    assert response.data["from_employer"] is True
    note = Note.objects.get(pk=response.data["id"])
    assert note.note_type == NoteType.EXTERNAL_MESSAGE
    assert note.author == user
    assert note.content_object == application


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_employer_message_does_not_count_as_unread(employer_setup):
    client, application, _ = employer_setup
    client.post(_send_url(application), {"content": "Hi"}, format="json")

    url = reverse(
        "v1:handlernotes-unread-messages-count", kwargs={"pk": application.pk}
    )
    assert client.get(url).data["count"] == 0


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize("content", ["", "   "])
def test_empty_message_rejected(employer_setup, content):
    client, application, _ = employer_setup
    response = client.post(_send_url(application), {"content": content}, format="json")
    assert response.status_code == status.HTTP_400_BAD_REQUEST


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_employer_cannot_send_to_other_company_application(employer_setup):
    client, _, _ = employer_setup
    other = EmployerApplicationFactory(
        company=CompanyFactory(), status=EmployerApplicationStatus.SUBMITTED
    )
    response = client.post(_send_url(other), {"content": "Hi"}, format="json")
    assert response.status_code == status.HTTP_403_FORBIDDEN
    assert (
        client.get(
            reverse("v1:handlernotes-external-messages", kwargs={"pk": other.pk})
        ).status_code
        == status.HTTP_403_FORBIDDEN
    )
    assert (
        client.post(
            reverse("v1:handlernotes-mark-read", kwargs={"pk": other.pk})
        ).status_code
        == status.HTTP_403_FORBIDDEN
    )
    assert not Note.objects.exists()


@pytest.mark.django_db
def test_unauthenticated_cannot_send(api_client):
    application = EmployerApplicationFactory()
    response = api_client.post(_send_url(application), {"content": "Hi"}, format="json")
    assert response.status_code in (
        status.HTTP_401_UNAUTHORIZED,
        status.HTTP_403_FORBIDDEN,
    )


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_handler_cannot_send_as_employer(staff_client):
    application = EmployerApplicationFactory()
    response = staff_client.post(
        _send_url(application), {"content": "Hi"}, format="json"
    )
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_message_moves_requested_application_to_provided(employer_setup):
    client, application, _ = employer_setup
    application.status = EmployerApplicationStatus.ADDITIONAL_INFORMATION_REQUESTED
    application.save()

    response = client.post(_send_url(application), {"content": "Info"}, format="json")

    assert response.status_code == status.HTTP_201_CREATED
    application.refresh_from_db()
    assert (
        application.status == EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED
    )
    assert application.additional_info_provided_at is not None


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_message_does_not_change_other_statuses(employer_setup):
    client, application, _ = employer_setup

    client.post(_send_url(application), {"content": "Hi"}, format="json")

    application.refresh_from_db()
    assert application.status == EmployerApplicationStatus.SUBMITTED


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
@pytest.mark.parametrize(
    "app_status",
    [
        EmployerApplicationStatus.ADDITIONAL_INFORMATION_PROVIDED,
        EmployerApplicationStatus.APPLICATION_HANDLING,
    ],
)
def test_employer_keeps_messaging_access_in_messaging_statuses(
    employer_setup, app_status
):
    client, application, _ = employer_setup
    application.status = app_status
    application.save()

    kwargs = {"pk": application.pk}
    send_response = client.post(
        _send_url(application), {"content": "More"}, format="json"
    )
    assert send_response.status_code == status.HTTP_201_CREATED

    messages_response = client.get(
        reverse("v1:handlernotes-external-messages", kwargs=kwargs)
    )
    assert messages_response.status_code == status.HTTP_200_OK
    assert [message["content"] for message in messages_response.data] == ["More"]
    assert (
        client.get(
            reverse("v1:handlernotes-unread-messages-count", kwargs=kwargs)
        ).status_code
        == status.HTTP_200_OK
    )
    assert (
        client.post(reverse("v1:handlernotes-mark-read", kwargs=kwargs)).status_code
        == status.HTTP_200_OK
    )

    detail_response = client.get(
        reverse("v1:employerapplication-detail", kwargs=kwargs)
    )
    assert detail_response.status_code == status.HTTP_404_NOT_FOUND


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_employer_cannot_read_or_send_messages_for_disallowed_status(employer_setup):
    client, application, _ = employer_setup
    application.status = EmployerApplicationStatus.PAYMENT_REVIEW
    application.save()
    kwargs = {"pk": application.pk}

    assert (
        client.get(
            reverse("v1:handlernotes-external-messages", kwargs=kwargs)
        ).status_code
        == status.HTTP_403_FORBIDDEN
    )
    assert (
        client.post(
            _send_url(application), {"content": "Hi"}, format="json"
        ).status_code
        == status.HTTP_403_FORBIDDEN
    )
    assert not Note.objects.exists()
    assert (
        client.post(reverse("v1:handlernotes-mark-read", kwargs=kwargs)).status_code
        == status.HTTP_403_FORBIDDEN
    )


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_employer_cannot_send_message_on_draft_but_can_read_messages(employer_setup):
    client, application, _ = employer_setup
    application.status = EmployerApplicationStatus.DRAFT
    application.save()
    kwargs = {"pk": application.pk}

    assert (
        client.post(
            _send_url(application), {"content": "Hi"}, format="json"
        ).status_code
        == status.HTTP_403_FORBIDDEN
    )
    assert not Note.objects.exists()
    assert (
        client.get(
            reverse("v1:handlernotes-unread-messages-count", kwargs=kwargs)
        ).status_code
        == status.HTTP_200_OK
    )
    assert (
        client.get(
            reverse("v1:handlernotes-external-messages", kwargs=kwargs)
        ).status_code
        == status.HTTP_200_OK
    )
