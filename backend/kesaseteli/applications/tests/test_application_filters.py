import pytest
from django.test import RequestFactory

from applications.api.v1.views import EmployerApplicationFilter, YouthApplicationFilter
from applications.models import EmployerApplication, YouthApplication
from common.tests.factories import (
    CompanyFactory,
    EmployerApplicationFactory,
    EmployerSummerVoucherFactory,
    YouthApplicationFactory,
    YouthSummerVoucherFactory,
)
from shared.common.tests.factories import StaffUserFactory


@pytest.fixture
def rf():
    return RequestFactory()


# ==========================================
# YouthApplicationFilter Tests
# ==========================================


@pytest.mark.django_db
def test_youth_application_filter_search_matches_first_name(rf):
    app1 = YouthApplicationFactory(first_name="Alexander", last_name="Smith")
    app2 = YouthApplicationFactory(first_name="Beatrice", last_name="Johnson")

    request = rf.get("/v1/youthapplications/", {"search": "Alex"})
    filter_set = YouthApplicationFilter(
        request.GET, queryset=YouthApplication.objects.all(), request=request
    )
    result = filter_set.qs

    assert app1 in result
    assert app2 not in result


@pytest.mark.django_db
def test_youth_application_filter_search_matches_last_name(rf):
    app1 = YouthApplicationFactory(first_name="Alexander", last_name="Smith")
    app2 = YouthApplicationFactory(first_name="Beatrice", last_name="Johnson")

    request = rf.get("/v1/youthapplications/", {"search": "John"})
    filter_set = YouthApplicationFilter(
        request.GET, queryset=YouthApplication.objects.all(), request=request
    )
    result = filter_set.qs

    assert app2 in result
    assert app1 not in result


@pytest.mark.django_db
def test_youth_application_filter_search_matches_full_name_and_case_insensitive(rf):
    app1 = YouthApplicationFactory(first_name="Ada", last_name="Lovelace")
    app2 = YouthApplicationFactory(first_name="Alan", last_name="Turing")

    # Search spanning first and last name in lowercase
    request = rf.get("/v1/youthapplications/", {"search": "ada love"})
    filter_set = YouthApplicationFilter(
        request.GET, queryset=YouthApplication.objects.all(), request=request
    )
    result = filter_set.qs

    assert app1 in result
    assert app2 not in result


@pytest.mark.django_db
def test_youth_application_filter_search_empty_or_none_returns_all(rf):
    app1 = YouthApplicationFactory(first_name="Ada", last_name="Lovelace")
    app2 = YouthApplicationFactory(first_name="Alan", last_name="Turing")

    # Empty search string
    request = rf.get("/v1/youthapplications/", {"search": ""})
    filter_set = YouthApplicationFilter(
        request.GET, queryset=YouthApplication.objects.all(), request=request
    )
    assert set(filter_set.qs) == {app1, app2}

    # Direct method call with empty value and None
    filter_instance = YouthApplicationFilter(request=request)
    qs = YouthApplication.objects.all()
    assert set(filter_instance.filter_search(qs, "search", "")) == {app1, app2}
    assert set(filter_instance.filter_search(qs, "search", None)) == {app1, app2}


@pytest.mark.django_db
def test_youth_application_filter_search_no_match(rf):
    YouthApplicationFactory(first_name="Ada", last_name="Lovelace")

    request = rf.get("/v1/youthapplications/", {"search": "NonExistentName"})
    filter_set = YouthApplicationFilter(
        request.GET, queryset=YouthApplication.objects.all(), request=request
    )
    assert filter_set.qs.count() == 0


@pytest.mark.django_db
def test_youth_application_filter_is_assigned_to_me(rf):
    user1 = StaffUserFactory()
    user2 = StaffUserFactory()

    app_assigned_user1 = YouthApplicationFactory(assignee=user1)
    app_assigned_user2 = YouthApplicationFactory(assignee=user2)
    app_unassigned = YouthApplicationFactory(assignee=None)

    # When is_assigned_to_me is True / "true" / "1" for user1
    request = rf.get("/v1/youthapplications/", {"is_assigned_to_me": "true"})
    request.user = user1
    filter_set = YouthApplicationFilter(
        request.GET, queryset=YouthApplication.objects.all(), request=request
    )
    result = filter_set.qs

    assert app_assigned_user1 in result
    assert app_assigned_user2 not in result
    assert app_unassigned not in result

    # When is_assigned_to_me is False / "false" / "0"
    request_false = rf.get("/v1/youthapplications/", {"is_assigned_to_me": "false"})
    request_false.user = user1
    filter_set_false = YouthApplicationFilter(
        request_false.GET,
        queryset=YouthApplication.objects.all(),
        request=request_false,
    )
    assert set(filter_set_false.qs) == {
        app_assigned_user1,
        app_assigned_user2,
        app_unassigned,
    }

    # Direct method call with False
    filter_instance = YouthApplicationFilter(request=request)
    assert set(
        filter_instance.filter_is_assigned_to_me(
            YouthApplication.objects.all(), "is_assigned_to_me", False
        )
    ) == {app_assigned_user1, app_assigned_user2, app_unassigned}


# ==========================================
# EmployerApplicationFilter Tests
# ==========================================


@pytest.mark.django_db
def test_employer_application_filter_search_by_company_name(rf):
    company1 = CompanyFactory(name="Acme Corporation")
    company2 = CompanyFactory(name="Globex Inc")

    app1 = EmployerApplicationFactory(company=company1)
    app2 = EmployerApplicationFactory(company=company2)

    request = rf.get("/v1/employerapplications/", {"search": "Acme"})
    filter_set = EmployerApplicationFilter(
        request.GET, queryset=EmployerApplication.objects.all(), request=request
    )
    result = filter_set.qs

    assert app1 in result
    assert app2 not in result


@pytest.mark.django_db
def test_employer_application_filter_search_by_contact_person_name(rf):
    app1 = EmployerApplicationFactory(contact_person_name="John Doe")
    app2 = EmployerApplicationFactory(contact_person_name="Jane Roe")

    request = rf.get("/v1/employerapplications/", {"search": "John"})
    filter_set = EmployerApplicationFilter(
        request.GET, queryset=EmployerApplication.objects.all(), request=request
    )
    result = filter_set.qs

    assert app1 in result
    assert app2 not in result


@pytest.mark.django_db
def test_employer_application_filter_search_by_bank_account_number(rf):
    app1 = EmployerApplicationFactory(bank_account_number="FI1234567890123456")
    app2 = EmployerApplicationFactory(bank_account_number="FI9876543210987654")

    # Search with whitespace in search term
    request = rf.get("/v1/employerapplications/", {"search": "FI12 3456"})
    filter_set = EmployerApplicationFilter(
        request.GET, queryset=EmployerApplication.objects.all(), request=request
    )
    result = filter_set.qs

    assert app1 in result
    assert app2 not in result


@pytest.mark.django_db
def test_employer_application_filter_search_by_voucher_serial_number(rf):
    app1 = EmployerApplicationFactory()
    y_voucher1 = YouthSummerVoucherFactory(summer_voucher_serial_number=123456)
    EmployerSummerVoucherFactory(application=app1, youth_summer_voucher=y_voucher1)

    app2 = EmployerApplicationFactory()
    y_voucher2 = YouthSummerVoucherFactory(summer_voucher_serial_number=98765)
    EmployerSummerVoucherFactory(application=app2, youth_summer_voucher=y_voucher2)

    # Search using full showable serial number of app1
    request1 = rf.get(
        "/v1/employerapplications/",
        {"search": y_voucher1.user_showable_serial_number},
    )
    filter_set1 = EmployerApplicationFilter(
        request1.GET, queryset=EmployerApplication.objects.all(), request=request1
    )
    assert set(filter_set1.qs) == {app1}

    # Search using mixed-case full user showable serial number
    assert y_voucher1.user_showable_serial_number == "3rj-076"
    request2 = rf.get("/v1/employerapplications/", {"search": "3Rj-076"})
    filter_set2 = EmployerApplicationFilter(
        request2.GET, queryset=EmployerApplication.objects.all(), request=request2
    )
    assert set(filter_set2.qs) == {app1}


@pytest.mark.django_db
def test_employer_application_filter_search_by_obsolete_unclean_serial_number(rf):
    # app1 has a linked youth summer voucher with serial number 98765
    app1 = EmployerApplicationFactory()
    y_voucher = YouthSummerVoucherFactory(summer_voucher_serial_number=98765)
    EmployerSummerVoucherFactory(application=app1, youth_summer_voucher=y_voucher)

    # app2 has an unlinked voucher with obsolete serial number partially matching 98765
    app2 = EmployerApplicationFactory()
    EmployerSummerVoucherFactory(
        application=app2,
        youth_summer_voucher=None,
        _obsolete_unclean_serial_number="ABC9876543TEST",
    )

    # app3 has an unlinked voucher with unrelated serial number
    app3 = EmployerApplicationFactory()
    EmployerSummerVoucherFactory(
        application=app3,
        youth_summer_voucher=None,
        _obsolete_unclean_serial_number="11111",
    )

    request = rf.get("/v1/employerapplications/", {"search": "98765"})
    filter_set = EmployerApplicationFilter(
        request.GET, queryset=EmployerApplication.objects.all(), request=request
    )
    result = filter_set.qs

    assert app1 in result  # Exact match using serial number
    assert app2 in result  # Substring match using obsolete unclean serial number
    assert app3 not in result


@pytest.mark.django_db
def test_employer_application_filter_search_unlinked_voucher_serial_returns_no_match(
    rf,
):
    app = EmployerApplicationFactory()
    y_voucher = YouthSummerVoucherFactory(summer_voucher_serial_number=123456)
    EmployerSummerVoucherFactory(application=app, youth_summer_voucher=y_voucher)

    # Create unlinked youth voucher
    unlinked_voucher = YouthSummerVoucherFactory(summer_voucher_serial_number=555555)

    request = rf.get(
        "/v1/employerapplications/",
        {"search": unlinked_voucher.user_showable_serial_number},
    )
    filter_set = EmployerApplicationFilter(
        request.GET, queryset=EmployerApplication.objects.all(), request=request
    )
    assert filter_set.qs.count() == 0


@pytest.mark.django_db
def test_employer_application_filter_search_distinct_results(rf):
    app = EmployerApplicationFactory(contact_person_name="Duplicate Match")
    # Add multiple vouchers to the same application
    y_voucher = YouthSummerVoucherFactory(summer_voucher_serial_number=123456)
    EmployerSummerVoucherFactory(application=app, youth_summer_voucher=y_voucher)
    EmployerSummerVoucherFactory(application=app, youth_summer_voucher=y_voucher)

    request = rf.get("/v1/employerapplications/", {"search": "Duplicate"})
    filter_set = EmployerApplicationFilter(
        request.GET, queryset=EmployerApplication.objects.all(), request=request
    )
    result = list(filter_set.qs)
    assert len(result) == 1
    assert result[0] == app


@pytest.mark.django_db
def test_employer_application_filter_search_empty_or_none_returns_all(rf):
    app1 = EmployerApplicationFactory()
    app2 = EmployerApplicationFactory()

    request = rf.get("/v1/employerapplications/", {"search": ""})
    filter_set = EmployerApplicationFilter(
        request.GET, queryset=EmployerApplication.objects.all(), request=request
    )
    assert set(filter_set.qs) == {app1, app2}

    # Direct method call with empty value and None
    filter_instance = EmployerApplicationFilter(request=request)
    qs = EmployerApplication.objects.all()
    assert set(filter_instance.filter_search(qs, "search", "")) == {app1, app2}
    assert set(filter_instance.filter_search(qs, "search", None)) == {app1, app2}


@pytest.mark.django_db
def test_employer_application_filter_is_assigned_to_me(rf):
    user1 = StaffUserFactory()
    user2 = StaffUserFactory()

    app_assigned_user1 = EmployerApplicationFactory(assignee=user1)
    app_assigned_user2 = EmployerApplicationFactory(assignee=user2)
    app_unassigned = EmployerApplicationFactory(assignee=None)

    # When is_assigned_to_me is True / "true" / "1" for user1
    request = rf.get("/v1/employerapplications/", {"is_assigned_to_me": "true"})
    request.user = user1
    filter_set = EmployerApplicationFilter(
        request.GET, queryset=EmployerApplication.objects.all(), request=request
    )
    result = filter_set.qs

    assert app_assigned_user1 in result
    assert app_assigned_user2 not in result
    assert app_unassigned not in result

    # When is_assigned_to_me is False / "false" / "0"
    request_false = rf.get("/v1/employerapplications/", {"is_assigned_to_me": "false"})
    request_false.user = user1
    filter_set_false = EmployerApplicationFilter(
        request_false.GET,
        queryset=EmployerApplication.objects.all(),
        request=request_false,
    )
    assert set(filter_set_false.qs) == {
        app_assigned_user1,
        app_assigned_user2,
        app_unassigned,
    }

    # Direct method call with False
    filter_instance = EmployerApplicationFilter(request=request)
    assert set(
        filter_instance.filter_is_assigned_to_me(
            EmployerApplication.objects.all(), "is_assigned_to_me", False
        )
    ) == {app_assigned_user1, app_assigned_user2, app_unassigned}
