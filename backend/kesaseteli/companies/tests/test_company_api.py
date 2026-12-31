import copy
import re
from unittest import mock

import pytest
from django.conf import settings
from django.test import override_settings

from applications.enums import OrganizationType
from companies.api.v1.serializers import CompanySerializer
from companies.models import Company
from companies.tests.data.company_data import (
    DUMMY_COMPANY_DATA,
    DUMMY_SERVICE_BUS_RESPONSE,
)


def get_company_api_url():
    return "/v1/company/"


def set_up_mock_requests(ytj_response: dict, requests_mock):
    """
    Set up the mock responses.
    """
    requests_mock.post(f"{settings.SERVICE_BUS_BASE_URL}/GetCompany", json=ytj_response)


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
def test_get_mock_company(api_client):
    response = api_client.get(get_company_api_url())

    assert response.status_code == 200

    company = Company.objects.first()
    assert response.data["business_id"] == company.business_id
    assert response.data["name"] == company.name


@pytest.mark.django_db
@override_settings(NEXT_PUBLIC_MOCK_FLAG=True)
def test_get_mock_company_not_found_from_ytj(api_client):
    api_client.credentials(HTTP_SESSION_ID="-1")
    response = api_client.get(get_company_api_url())

    assert response.status_code == 200
    assert response.data["name"] == DUMMY_COMPANY_DATA["name"]
    assert response.data["business_id"] == DUMMY_COMPANY_DATA["business_id"]

    for field in [
        f
        for f in Company._meta.fields
        if f.name
        not in ["id", "name", "business_id", "ytj_json", "created_at", "modified_at"]
    ]:
        assert response.data.get(field.name, "") == ""


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    EAUTHORIZATIONS_BASE_URL="http://example.com",
    EAUTHORIZATIONS_CLIENT_ID="test",
    EAUTHORIZATIONS_CLIENT_SECRET="test",
)
def test_get_company_organization_roles_error(api_client, requests_mock, user, caplog):
    session = api_client.session
    session.pop("organization_roles")
    session.save()

    matcher = re.compile(re.escape(settings.EAUTHORIZATIONS_BASE_URL))
    requests_mock.get(matcher, text="Error", status_code=401)

    response = api_client.get(get_company_api_url())

    assert response.status_code == 404
    assert (
        response.data["detail"]
        == "Unable to fetch organization roles from eauthorizations API"
    )
    assert "Unable to fetch organization roles from eauthorizations API" in caplog.text


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    SERVICE_BUS_BASE_URL="http://example.com",
)
def test_get_company_from_ytj(api_client, requests_mock):
    session = api_client.session
    session.pop("organization_roles")
    session.save()

    Company.objects.all().delete()

    set_up_mock_requests(DUMMY_SERVICE_BUS_RESPONSE, requests_mock)

    org_roles_json = {
        "name": "Activenakusteri Oy",
        "identifier": "0877830-0",
        "complete": True,
        "roles": ["NIMKO"],
    }

    with mock.patch(
        "companies.services.get_organization_roles", return_value=org_roles_json
    ):
        response = api_client.get(get_company_api_url())

    assert response.status_code == 200

    company = Company.objects.first()
    company_data = CompanySerializer(company).data

    assert response.data == company_data
    assert (
        response.data["business_id"]
        == DUMMY_SERVICE_BUS_RESPONSE["GetCompanyResult"]["Company"]["BusinessId"]
    )
    for field in ["company_form", "industry", "street_address", "postcode", "city"]:
        assert response.data[field]


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    YTJ_BASE_URL="http://example.com/v3",
)
def test_get_company_not_found_from_ytj(api_client, requests_mock, user):
    matcher = re.compile(re.escape(settings.SERVICE_BUS_BASE_URL))
    requests_mock.post(matcher, text="Error", status_code=404)

    org_roles_json = {
        "name": "Activenakusteri Oy",
        "identifier": "0877830-0",
        "complete": True,
        "roles": ["NIMKO"],
    }

    with mock.patch(
        "companies.services.get_organization_roles", return_value=org_roles_json
    ):
        response = api_client.get(get_company_api_url())

    assert response.status_code == 200
    assert response.data["name"] == org_roles_json["name"]
    assert response.data["business_id"] == org_roles_json["identifier"]

    for field in [
        f
        for f in Company._meta.fields
        if f.name
        not in [
            "id",
            "name",
            "business_id",
            "organization_type",
            "ytj_json",
            "created_at",
            "modified_at",
        ]
    ]:
        assert response.data.get(field.name, "") == ""
    assert response.data.get("organization_type") == OrganizationType.COMPANY


@pytest.mark.django_db
@override_settings(
    NEXT_PUBLIC_MOCK_FLAG=False,
    YTJ_BASE_URL="http://example.com/v3",
)
def test_get_company_from_ytj_invalid_response(api_client, requests_mock, user, caplog):
    sb_response = copy.deepcopy(DUMMY_SERVICE_BUS_RESPONSE)
    # Simulate invalid data: empty companies list or no addresses
    sb_response["GetCompanyResult"]["Company"]["PostalAddress"] = []
    set_up_mock_requests(sb_response, requests_mock)

    org_roles_json = {
        "name": "Activenakusteri Oy",
        "identifier": "0877830-0",
        "complete": True,
        "roles": ["NIMKO"],
    }

    with mock.patch(
        "companies.services.get_organization_roles", return_value=org_roles_json
    ):
        response = api_client.get(get_company_api_url())

    assert response.status_code == 200
    assert response.data["name"] == org_roles_json["name"]
    assert response.data["business_id"] == org_roles_json["identifier"]
    assert "Service bus parsing error for business_id" in caplog.text

    for field in [
        f
        for f in Company._meta.fields
        if f.name
        not in [
            "id",
            "name",
            "business_id",
            "organization_type",
            "ytj_json",
            "created_at",
            "modified_at",
        ]
    ]:
        assert response.data.get(field.name, "") == ""
    assert response.data.get("organization_type") == OrganizationType.COMPANY
