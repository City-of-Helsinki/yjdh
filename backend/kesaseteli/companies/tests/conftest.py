import copy

import pytest

from common.tests.conftest import *  # noqa
from companies.tests.data.company_data import (
    DUMMY_SERVICE_BUS_RESPONSE,
    DUMMY_YTJ_RESPONSE,
)


@pytest.fixture
def mock_ytj_response():
    def _mock_ytj_response(
        business_id: str,
        name: str,
        company_form: str = "Osakeyhtiö",
        city: str = "HELSINKI",
        street: str = "Testikatu 1",
        postcode: str = "00100",
        industry: str = "IT-palvelut",
    ) -> dict:
        ytj_api_data = copy.deepcopy(DUMMY_YTJ_RESPONSE)
        ytj_api_data["companies"][0]["businessId"]["value"] = business_id
        ytj_api_data["companies"][0]["names"][0]["name"] = name
        ytj_api_data["companies"][0]["companyForms"][0]["descriptions"][0][
            "description"
        ] = company_form
        ytj_api_data["companies"][0]["addresses"][0]["street"] = street
        ytj_api_data["companies"][0]["addresses"][0]["postCode"] = postcode
        ytj_api_data["companies"][0]["addresses"][0]["postOffices"][0]["city"] = city
        ytj_api_data["companies"][0]["mainBusinessLine"]["descriptions"][0][
            "description"
        ] = industry
        return ytj_api_data

    return _mock_ytj_response


@pytest.fixture
def mock_service_bus_response():
    def _mock_service_bus_response(
        business_id: str,
        name: str,
        company_form: str = "Osakeyhtiö",
        city: str = "HELSINKI",
        street: str = "Testikatu 1",
        postcode: str = "00100",
        industry: str = "IT-palvelut",
    ) -> dict:
        service_bus_api_data = copy.deepcopy(DUMMY_SERVICE_BUS_RESPONSE)
        service_bus_api_data["GetCompanyResult"]["Company"]["BusinessId"] = business_id
        service_bus_api_data["GetCompanyResult"]["Company"]["TradeName"]["Name"] = name
        service_bus_api_data["GetCompanyResult"]["Company"]["LegalForm"]["Type"][
            "Descriptions"
        ]["CodeDescription"][0]["Description"] = company_form
        service_bus_api_data["GetCompanyResult"]["Company"]["PostalAddress"][
            "DomesticAddress"
        ]["Street"] = street
        service_bus_api_data["GetCompanyResult"]["Company"]["PostalAddress"][
            "DomesticAddress"
        ]["PostalCode"] = postcode
        service_bus_api_data["GetCompanyResult"]["Company"]["PostalAddress"][
            "DomesticAddress"
        ]["City"] = city
        service_bus_api_data["GetCompanyResult"]["Company"]["BusinessLine"]["Type"][
            "Descriptions"
        ]["CodeDescription"][0]["Description"] = industry
        return service_bus_api_data

    return _mock_service_bus_response
