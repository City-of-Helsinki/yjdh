import pytest
from django.test import override_settings
from django.urls import reverse
from rest_framework import status

from handler_notes.enums import MessageTargetGroup
from handler_notes.tests.factories import TemplateFactory


@pytest.mark.django_db
def test_get_templates_all(staff_client):
    """Test getting templates without type filter returns all templates."""
    TemplateFactory(target_group=MessageTargetGroup.EMPLOYER, heading="Employer 1")
    TemplateFactory(target_group=MessageTargetGroup.YOUTH, heading="Youth 1")

    url = reverse("v1:templates-list")
    response = staff_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 2


@pytest.mark.django_db
def test_get_templates_filtered_by_type_youth(staff_client):
    """Test getting templates with type=youth returns only youth templates."""
    TemplateFactory(
        target_group=MessageTargetGroup.EMPLOYER, heading="Employer Template"
    )
    youth_template = TemplateFactory(
        target_group=MessageTargetGroup.YOUTH, heading="Youth Template"
    )

    url = reverse("v1:templates-list")
    response = staff_client.get(f"{url}?target_group=youth")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == str(youth_template.id)
    assert response.data[0]["heading"] == "Youth Template"
    assert response.data[0]["target_group"] == MessageTargetGroup.YOUTH.value


@pytest.mark.django_db
def test_get_templates_filtered_by_type_employer(staff_client):
    """Test getting templates with type=employer returns only employer templates."""
    emp_template = TemplateFactory(
        target_group=MessageTargetGroup.EMPLOYER, heading="Employer Template"
    )
    TemplateFactory(target_group=MessageTargetGroup.YOUTH, heading="Youth Template")

    url = reverse("v1:templates-list")
    response = staff_client.get(f"{url}?target_group=employer")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == str(emp_template.id)
    assert response.data[0]["heading"] == "Employer Template"
    assert response.data[0]["target_group"] == MessageTargetGroup.EMPLOYER.value


@pytest.mark.django_db
def test_get_templates_case_insensitive(staff_client):
    """Test type filter works regardless of case (e.g., Youth, EMPLOYER)."""
    TemplateFactory(target_group=MessageTargetGroup.EMPLOYER, heading="Employer 1")
    youth_template = TemplateFactory(
        target_group=MessageTargetGroup.YOUTH, heading="Youth 1"
    )

    url = reverse("v1:templates-list")
    response = staff_client.get(f"{url}?target_group=Youth")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == str(youth_template.id)


@pytest.mark.django_db
def test_get_templates_unknown_type(staff_client):
    """Test filtering with unknown type returns an empty list."""
    TemplateFactory(target_group=MessageTargetGroup.EMPLOYER)
    TemplateFactory(target_group=MessageTargetGroup.YOUTH)

    url = reverse("v1:templates-list")
    response = staff_client.get(f"{url}?target_group=nonexistent")

    assert response.status_code == status.HTTP_200_OK
    assert response.data == []


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_templates_permissions_unauthenticated(api_client):
    """Test getting templates fails with 401/403 for unauthenticated user."""
    url = reverse("v1:templates-list")
    response = api_client.get(url)
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_templates_permissions_non_handler(api_client, user):
    """Test getting templates fails with 403 for authenticated non-handler user."""
    url = reverse("v1:templates-list")
    api_client.force_authenticate(user=user)
    response = api_client.get(url)
    assert response.status_code == status.HTTP_403_FORBIDDEN


@pytest.mark.django_db
def test_get_templates_includes_tag_and_filters_lang_case_insensitively(staff_client):
    """Response exposes tag and lang filter matches case-insensitively."""
    template = TemplateFactory(
        target_group=MessageTargetGroup.EMPLOYER,
        language="fi",
        tag="thank_you",
    )
    TemplateFactory(
        target_group=MessageTargetGroup.EMPLOYER,
        language="sv",
        tag="thank_you",
    )

    url = reverse("v1:templates-list")
    response = staff_client.get(f"{url}?lang=FI")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == str(template.id)
    assert response.data[0]["tag"] == "thank_you"


@pytest.mark.django_db
def test_templates_api_is_read_only_for_handlers(staff_client):
    """Handlers cannot create, modify, or delete templates via REST API."""
    template = TemplateFactory(target_group=MessageTargetGroup.EMPLOYER)
    list_url = reverse("v1:templates-list")
    detail_url = reverse("v1:templates-detail", kwargs={"pk": template.pk})
    payload = {
        "heading": "Updated",
        "text": "Updated text",
        "language": "fi",
        "target_group": MessageTargetGroup.EMPLOYER.value,
        "tag": "custom",
    }

    assert staff_client.post(list_url, payload).status_code == (
        status.HTTP_405_METHOD_NOT_ALLOWED
    )
    assert staff_client.put(detail_url, payload).status_code == (
        status.HTTP_405_METHOD_NOT_ALLOWED
    )
    assert staff_client.patch(detail_url, {"heading": "X"}).status_code == (
        status.HTTP_405_METHOD_NOT_ALLOWED
    )
    assert staff_client.delete(detail_url).status_code == (
        status.HTTP_405_METHOD_NOT_ALLOWED
    )
