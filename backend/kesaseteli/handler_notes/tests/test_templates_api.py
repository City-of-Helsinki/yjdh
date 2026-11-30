import pytest
from django.test import override_settings
from django.urls import reverse
from rest_framework import status

from handler_notes.enums import TargetGroup
from handler_notes.tests.factories import TemplateFactory


@pytest.mark.django_db
def test_get_templates_all(staff_client):
    """Test getting templates without type filter returns all templates."""
    TemplateFactory(target_group=TargetGroup.EMPLOYER, heading="Employer 1")
    TemplateFactory(target_group=TargetGroup.YOUT, heading="Youth 1")

    url = reverse("v1:templates-list")
    response = staff_client.get(url)

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 2


@pytest.mark.django_db
def test_get_templates_filtered_by_type_youth(staff_client):
    """Test getting templates with type=youth returns only youth templates."""
    emp_template = TemplateFactory(
        target_group=TargetGroup.EMPLOYER, heading="Employer Template"
    )
    youth_template = TemplateFactory(
        target_group=TargetGroup.YOUT, heading="Youth Template"
    )

    url = reverse("v1:templates-list")
    response = staff_client.get(f"{url}?type=youth")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == str(youth_template.id)
    assert response.data[0]["heading"] == "Youth Template"
    assert response.data[0]["target_group"] == TargetGroup.YOUT.value


@pytest.mark.django_db
def test_get_templates_filtered_by_type_employer(staff_client):
    """Test getting templates with type=employer returns only employer templates."""
    emp_template = TemplateFactory(
        target_group=TargetGroup.EMPLOYER, heading="Employer Template"
    )
    youth_template = TemplateFactory(
        target_group=TargetGroup.YOUT, heading="Youth Template"
    )

    url = reverse("v1:templates-list")
    response = staff_client.get(f"{url}?type=employer")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == str(emp_template.id)
    assert response.data[0]["heading"] == "Employer Template"
    assert response.data[0]["target_group"] == TargetGroup.EMPLOYER.value


@pytest.mark.django_db
def test_get_templates_case_insensitive(staff_client):
    """Test type filter works regardless of case (e.g., Youth, EMPLOYER)."""
    TemplateFactory(target_group=TargetGroup.EMPLOYER, heading="Employer 1")
    youth_template = TemplateFactory(
        target_group=TargetGroup.YOUT, heading="Youth 1"
    )

    url = reverse("v1:templates-list")
    response = staff_client.get(f"{url}?type=Youth")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.data) == 1
    assert response.data[0]["id"] == str(youth_template.id)


@pytest.mark.django_db
def test_get_templates_unknown_type(staff_client):
    """Test filtering with unknown type returns an empty list."""
    TemplateFactory(target_group=TargetGroup.EMPLOYER)
    TemplateFactory(target_group=TargetGroup.YOUT)

    url = reverse("v1:templates-list")
    response = staff_client.get(f"{url}?type=nonexistent")

    assert response.status_code == status.HTTP_200_OK
    assert response.data == []


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_templates_permissions_unauthenticated(api_client):
    """Test getting templates fails with 401/403 for unauthenticated user."""
    url = reverse("v1:templates-list")
    response = api_client.get(url)
    assert response.status_code in [
        status.HTTP_401_UNAUTHORIZED,
        status.HTTP_403_FORBIDDEN,
    ]


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=False)
def test_templates_permissions_non_handler(api_client, user):
    """Test getting templates fails with 403 for authenticated non-handler user."""
    url = reverse("v1:templates-list")
    api_client.force_authenticate(user=user)
    response = api_client.get(url)
    assert response.status_code == status.HTTP_403_FORBIDDEN
