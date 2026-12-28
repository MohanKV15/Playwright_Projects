"""
Aeronautics E-Permitting Customer Portal - Page Object Model Fixtures
Provides decoupled dependency injection for portal pages.
"""

import pytest
from playwright.sync_api import Page
from pages.login.login_page import LoginPage
from pages.dashboard.dashboard_page import DashboardPage
from pages.dashboard.Applications.DA1_page import DA1Page
from pages.dashboard.Applications.DA2_page import DA2Page
from pages.payment.payment_page import PaymentPage


@pytest.fixture(scope="function")
def login_page(unauth_page: Page) -> LoginPage:
    """Fixture providing an initialized LoginPage instance in a clean unauthenticated context."""
    return LoginPage(unauth_page)


@pytest.fixture(scope="function")
def dashboard_page(page: Page) -> DashboardPage:
    """Fixture providing an initialized DashboardPage instance."""
    return DashboardPage(page)


@pytest.fixture(scope="function")
def da1_page(page: Page) -> DA1Page:
    """Fixture providing an initialized DA1Page instance."""
    return DA1Page(page)


@pytest.fixture(scope="function")
def da2_page(page: Page) -> DA2Page:
    """Fixture providing an initialized DA2Page instance."""
    return DA2Page(page)


@pytest.fixture(scope="function")
def payment_page(page: Page) -> PaymentPage:
    """Fixture providing an initialized PaymentPage instance."""
    return PaymentPage(page)
