import logging
import re
from typing import Optional
from playwright.sync_api import Page, expect
from pages.core.base_page import BasePage
from utils.config import Config

logger = logging.getLogger(__name__)


class LoginPage(BasePage):
    """
    Page Object representing the Aeronautics E-Permitting Customer Portal Login Page.
    Encapsulates all locators and authentication workflow interactions (positive, negative, empty).
    """

    def __init__(self, page: Page):
        super().__init__(page)

        # Login Form Inputs & Buttons
        self.email_input = page.locator("#Email, input[name='Email']")
        self.password_input = page.locator("#Password, input[name='Password']")
        self.login_button = page.locator("#btnAccountLogin, button:has-text('Login'), input[type='submit'][value='Login']")

        # Post-Login Landing Elements
        self.portal_header_text = page.get_by_text("Aeronautics E-Permitting Portal", exact=True)
        self.create_application_card = page.get_by_text("Create Application", exact=True)

        # Error & Validation Messages
        self.invalid_credentials_alert = page.locator(
            ".k-dialog:visible, .k-window:visible, .k-alert:visible, .alert-danger:visible, [role='alert']:visible"
        ).or_(page.get_by_text(re.compile(r"invalid|incorrect|failed|error", re.I)))
        self.modal_ok_button = page.locator(
            ".k-dialog:visible button:has-text('OK'), .k-window:visible button:has-text('OK'), button:has-text('OK')"
        ).first

        # Inline Field Validation Locators
        self.email_validation = page.locator(
            "#Email_validationMessage:visible, [data-valmsg-for='Email']:visible, span#Email-error:visible"
        )
        self.password_validation = page.locator(
            "#Password_validationMessage:visible, [data-valmsg-for='Password']:visible, span#Password-error:visible"
        )

    def navigate_to_login(self) -> "LoginPage":
        """Navigates to the Aeronautics Customer Portal login URL."""
        self.navigate(Config.LOGIN_URL)
        self._wait_for_loader()
        return self

    def verify_login_page_elements(self, timeout_ms: int = 15000) -> "LoginPage":
        """Asserts visibility of key login form inputs and Login button."""
        self.logger.info("Verifying Aeronautics login page elements")
        expect(self.email_input.first).to_be_visible(timeout=timeout_ms)
        expect(self.password_input.first).to_be_visible(timeout=timeout_ms)
        expect(self.login_button.first).to_be_visible(timeout=timeout_ms)
        return self

    def fill_email(self, email: str) -> "LoginPage":
        """Fills the email field."""
        self.logger.info(f"Filling Email: '{email}'")
        self.email_input.first.fill(email or "")
        return self

    def fill_password(self, password: str) -> "LoginPage":
        """Fills the password field."""
        self.logger.info("Filling Password")
        self.password_input.first.fill(password or "")
        return self

    def click_login(self) -> "LoginPage":
        """Clicks the Login button (#btnAccountLogin)."""
        self.logger.info("Clicking Login button")
        self.login_button.first.click()
        return self

    def login(self, email: str, password: str) -> "LoginPage":
        """Executes complete authentication flow."""
        self.fill_email(email)
        self.fill_password(password)
        self.click_login()
        self._wait_for_loader()
        return self

    def verify_successful_login(self, timeout_ms: int = 60000) -> "LoginPage":
        """Verifies successful authentication by confirming portal header or Create Application card."""
        self.logger.info("Verifying successful login on Aeronautics Customer Portal")
        self._wait_for_loader(timeout=20000)
        expect(self.portal_header_text.first.or_(self.create_application_card.first).first).to_be_visible(
            timeout=timeout_ms
        )
        return self

    def verify_invalid_login_popup(self, expected_text: Optional[str] = None, timeout_ms: int = 12000) -> "LoginPage":
        """Verifies an error alert modal appears for invalid credentials."""
        self.logger.info("Verifying invalid login error popup")
        expect(self.invalid_credentials_alert.first).to_be_visible(timeout=timeout_ms)
        if expected_text:
            expect(self.invalid_credentials_alert.first).to_contain_text(
                re.compile(re.escape(expected_text), re.I), timeout=timeout_ms
            )
        return self

    def dismiss_error_modal(self) -> "LoginPage":
        """Dismisses the Kendo error alert modal by clicking OK."""
        if self.modal_ok_button.is_visible():
            self.modal_ok_button.click()
            self.page.wait_for_timeout(300)
        else:
            self.kendo_dialog.handle_alert(pattern=r"error|invalid|ok", button_text="OK")
        return self

    def verify_empty_field_validations(
        self,
        expected_email_error: Optional[str] = "Email is mandatory",
        expected_password_error: Optional[str] = "Password is mandatory",
        timeout_ms: int = 10000,
    ) -> "LoginPage":
        """Verifies page stays on Login and displays mandatory field validation messages."""
        self.logger.info("Verifying empty credentials validation messages")
        expect(self.page).to_have_url(re.compile(r"Account", re.I), timeout=timeout_ms)
        expect(self.email_validation.first).to_be_visible(timeout=timeout_ms)
        expect(self.password_validation.first).to_be_visible(timeout=timeout_ms)
        if expected_email_error:
            expect(self.email_validation.first).to_contain_text(expected_email_error, timeout=timeout_ms)
        if expected_password_error:
            expect(self.password_validation.first).to_contain_text(expected_password_error, timeout=timeout_ms)
        return self
