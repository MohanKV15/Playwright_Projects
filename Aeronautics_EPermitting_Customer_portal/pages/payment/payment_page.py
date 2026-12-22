import re
from faker import Faker
from playwright.sync_api import Page
from pages.core.base_page import BasePage

fake = Faker("en_US")


class PaymentPage(BasePage):
    """
    Page Object for the Aeronautics E-Permitting Payment Gateway (/Checkout/Payment).
    Mirrors the standardized NJDOT Payment Gateway checkout flow.
    """

    def __init__(self, page: Page):
        super().__init__(page)
        self.pay_type_select = page.locator("#PayType")
        self.next_pay_type_btn = page.locator("#bntNextPayType")

        # Customer Information fields
        self.first_name_input = page.locator("#CustomerInfo_FirstName")
        self.last_name_input = page.locator("#CustomerInfo_LastName")
        self.address1_input = page.locator("#CustomerInfo_Address1")
        self.city_input = page.locator("#CustomerInfo_City")
        self.zip_input = page.locator("#CustomerInfo_Zip")
        self.phone_input = page.locator("#Phone")
        self.email_input = page.locator("#Email")
        self.next_customer_info_btn = page.locator("#bntNextCustomerInfo")

        # Card Details fields
        self.card_number_input = page.locator("#CCCardNumber")
        self.card_cvv_input = page.locator("#CCCardCVV")
        self.name_on_card_input = page.locator("#CCNameOnCard")
        self.exp_month_select = page.locator("#CCExpirationMonth")
        self.exp_year_select = page.locator("#CCExpirationYear")
        self.next_payment_info_btn = page.locator("#bntNextPaymentInfo")

        # Submit Payment
        self.submit_payment_btn = page.locator("#submitPayment")

    def select_credit_debit_card(self, timeout_ms: int = 90000) -> "PaymentPage":
        """Waits for redirect to /Checkout/Payment, selects Credit/Debit Card ('CC'), and clicks Next."""
        self.logger.info(f"Waiting for Payment Gateway (/Checkout/Payment). Current URL: {self.page.url}")
        self.page.wait_for_url(re.compile(r".*/Checkout/Payment", re.I), timeout=timeout_ms)
        self.page.wait_for_load_state("domcontentloaded")
        self._wait_for_loader()

        self.pay_type_select.wait_for(state="attached", timeout=15000)
        try:
            self.page.select_option("#PayType", "CC")
        except Exception:
            self.page.evaluate(
                """
                () => {
                    const el = document.getElementById('PayType');
                    if (el) {
                        el.value = 'CC';
                        el.dispatchEvent(new Event('change', { bubbles: true }));
                    }
                }
                """
            )

        self.next_pay_type_btn.wait_for(state="visible", timeout=15000)
        self.next_pay_type_btn.click()
        self.next_customer_info_btn.wait_for(state="visible", timeout=15000)
        return self

    def fill_customer_information(
        self,
        first_name: str = None,
        last_name: str = None,
        address1: str = "2064 Oak Tree Rd",
        city: str = "Edison",
        zip_code: str = "08820",
        phone: str = "5555555555",
        email: str = None,
    ) -> "PaymentPage":
        """Fills Customer Information on the Payment Gateway and advances to Card Details."""
        f_name = first_name or fake.first_name()
        l_name = last_name or fake.last_name()
        c_email = email or fake.email()
        self.logger.info(f"Filling Payment Customer Information for {f_name} {l_name}")

        self.first_name_input.fill(f_name)
        self.last_name_input.fill(l_name)
        self.address1_input.fill(address1)
        self.city_input.fill(city)
        self.zip_input.fill(zip_code)
        self.phone_input.fill(phone)
        self.email_input.fill(c_email)

        self.next_customer_info_btn.click()
        self.next_payment_info_btn.wait_for(state="visible", timeout=15000)
        return self

    def fill_card_details(
        self,
        card_number: str = "4111111111111111",
        cvv: str = "111",
        name_on_card: str = "QA Tester",
        exp_month: str = "03",
        exp_year: str = "2029",
    ) -> "PaymentPage":
        """Fills test Credit Card details and advances to Submit Payment."""
        self.logger.info("Filling Credit Card details on Payment Gateway")
        self.card_number_input.fill(card_number)
        self.card_cvv_input.fill(cvv)
        self.name_on_card_input.fill(name_on_card)
        self.page.select_option("#CCExpirationMonth", exp_month)
        self.page.select_option("#CCExpirationYear", exp_year)

        self.next_payment_info_btn.click()
        return self

    def submit_payment(self, timeout_ms: int = 120000) -> "PaymentPage":
        """Clicks Submit Payment and waits for Payment Successful confirmation."""
        self.logger.info("Submitting payment on Payment Gateway...")
        self.submit_payment_btn.wait_for(state="visible", timeout=30000)
        self.submit_payment_btn.scroll_into_view_if_needed()
        self.submit_payment_btn.click()
        self.page.get_by_text(re.compile(r"Payment Successful", re.I)).wait_for(timeout=timeout_ms)
        return self

    def verify_payment_success(self) -> "PaymentPage":
        """Verifies Payment Successful / Application Reference confirmation."""
        self.logger.info("Verifying Payment Successful confirmation")
        for pattern in [
            re.compile(r"Application Reference", re.I),
            re.compile(r"APG\d{3,}", re.I),
            re.compile(r"Payment Successful|Return Home", re.I),
        ]:
            try:
                self.page.get_by_text(pattern).first.wait_for(timeout=5000)
                return self
            except Exception:
                continue
        raise AssertionError("Payment success confirmation was not displayed.")

    def complete_card_payment(self) -> "PaymentPage":
        """Executes the full Credit/Debit Card payment flow end-to-end."""
        self.select_credit_debit_card()
        self.fill_customer_information()
        self.fill_card_details()
        self.submit_payment()
        self.verify_payment_success()
        return self

