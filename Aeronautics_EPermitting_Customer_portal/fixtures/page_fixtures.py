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
from pages.dashboard.Applications.DA3_page import DA3Page
from pages.dashboard.Applications.DA5_page import DA5Page
from pages.dashboard.Applications.DA6_page import DA6Page
from pages.dashboard.Applications.DA24_page import DA24Page
from pages.dashboard.Applications.DA27_page import DA27Page
from pages.dashboard.Applications.DA31_page import DA31Page
from pages.dashboard.Applications.DA1042_page import DA1042Page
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
def da3_page(page: Page) -> DA3Page:
    """Fixture providing an initialized DA3Page instance."""
    return DA3Page(page)


@pytest.fixture(scope="function")
def da5_page(page: Page) -> DA5Page:
    """Fixture providing an initialized DA5Page instance."""
    return DA5Page(page)


@pytest.fixture(scope="function")
def da6_page(page: Page) -> DA6Page:
    """Fixture providing an initialized DA6Page instance."""
    return DA6Page(page)


@pytest.fixture(scope="function")
def da24_page(page: Page) -> DA24Page:
    """Fixture providing an initialized DA24Page instance."""
    return DA24Page(page)


@pytest.fixture(scope="function")
def da27_page(page: Page) -> DA27Page:
    """Fixture providing an initialized DA27Page instance."""
    return DA27Page(page)


@pytest.fixture(scope="function")
def da31_page(page: Page) -> DA31Page:
    """Fixture providing an initialized DA31Page instance."""
    return DA31Page(page)


@pytest.fixture(scope="function")
def da1042_page(page: Page) -> DA1042Page:
    """Fixture providing an initialized DA1042Page instance."""
    return DA1042Page(page)


@pytest.fixture(scope="function")
def payment_page(page: Page) -> PaymentPage:
    """Fixture providing an initialized PaymentPage instance."""
    return PaymentPage(page)
