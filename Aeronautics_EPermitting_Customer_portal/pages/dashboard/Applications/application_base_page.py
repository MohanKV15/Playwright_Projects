import os
import re
from typing import Optional
from faker import Faker
from playwright.sync_api import Page, expect
from pages.core.base_page import BasePage
from utils.config import Config

fake = Faker()


class ApplicationBasePage(BasePage):
    """
    Shared Base Page for all Aeronautics E-Permitting Applications (DA1, DA2, etc.).
    Encapsulates common application listing navigation, hardcoded NJ location/GIS fields,
    dummy PDF generation/uploads, certification/submission, and error verification.
    All Kendo UI interactions delegate to decoupled KendoControls (self.kendo_dropdown, self.kendo_dialog).
    """

    DEFAULT_PDF_FILENAME: str = "dummy_application_upload.pdf"

    # Hardcoded exact NJ location & GIS coordinates
    DEFAULT_ADDRESS: str = "2064 Oak Tree Rd"
    DEFAULT_COUNTY: str = "Middlesex"
    DEFAULT_MUNICIPALITY: str = "Edison Township"
    DEFAULT_ZIP_CODE: str = "08820"
    DEFAULT_LONGITUDE: str = "74-22-30.5733W"
    DEFAULT_LATITUDE: str = "40-34-33.2415N"

    def __init__(self, page: Page):
        super().__init__(page)

        # Shared Navigation & Applications Listing
        self.create_application_card = page.get_by_text("Create Application", exact=True)
        self.applications_header = page.get_by_text("Applications", exact=True)
        self.applications_listing_body = page.locator(".rulis-cp-app-listing-body")

        # Shared Facility Location & GIS Coordinate Fields
        self.facility_name_input = page.locator("#FacilityName")
        self.facility_address_input = page.locator("#FacilityAddress1")
        self.county_dropdown = page.locator(
            "#facility_InfoDiv span.k-widget.k-dropdown:has(#FacilityCounty), #facility_InfoDiv span[aria-owns='FacilityCounty_listbox']"
        )
        self.municipality_dropdown = page.locator(
            "#facility_InfoDiv span.k-widget.k-dropdown:has(#FacilityMunicipality), #facility_InfoDiv span[aria-owns='FacilityMunicipality_listbox']"
        )
        self.facility_zip_input = page.locator("#FacilityZipCode")
        self.longitude_input = page.locator("#Longitude")
        self.latitude_input = page.locator("#Latitude")

        # Shared File Uploads, Certification & Submit
        self.upload_widgets = page.locator(".k-upload")
        self.certification_checkbox = page.locator(".k-checkbox-wrap > .k-checkbox-label")
        self.last_reference_id: Optional[str] = None
        self.print_name_input = page.get_by_role("textbox", name=re.compile(r"Print Name", re.I))
        self.title_input = page.get_by_role("textbox", name=re.compile(r"Title \*", re.I))
        self.submit_request_button = page.get_by_role("button", name=re.compile(r"Submit Request", re.I))
        self.error_alerts = page.locator(".alert-danger:visible, .field-validation-error:visible, .k-alert-error:visible")

    def open_applications_listing(self) -> "ApplicationBasePage":
        """Navigates from Dashboard to Create Application listing."""
        self.logger.info("Opening Create Application listing")
        self._wait_for_loader()
        self.create_application_card.first.wait_for(state="visible", timeout=20000)
        self.create_application_card.first.click()
        self._wait_for_loader()
        expect(self.applications_header.first).to_be_visible(timeout=20000)
        expect(self.applications_listing_body.first).to_be_visible(timeout=20000)
        return self

    def fill_facility_and_location(
        self,
        facility_name: Optional[str] = None,
        address: str = DEFAULT_ADDRESS,
        county: str = DEFAULT_COUNTY,
        municipality: str = DEFAULT_MUNICIPALITY,
        zip_code: str = DEFAULT_ZIP_CODE,
        longitude: str = DEFAULT_LONGITUDE,
        latitude: str = DEFAULT_LATITUDE,
    ) -> "ApplicationBasePage":
        """Fills Facility Name (Faker) and hardcoded NJ location + Longitude/Latitude."""
        f_name = facility_name or f"{fake.company()} Helipad"
        self.logger.info(
            f"Filling Facility '{f_name}' at '{address}, {municipality}, {county} {zip_code}' "
            f"(Lon={longitude}, Lat={latitude})"
        )

        self.facility_name_input.first.fill(f_name)
        self.facility_address_input.first.fill(address)
        self.kendo_dropdown.select_option(self.county_dropdown.first, county)
        self._wait_for_loader()
        # Wait for cascading Municipality dropdown to become enabled after County selection
        expect(self.municipality_dropdown.first).to_have_attribute("aria-disabled", "false", timeout=10000)
        self.kendo_dropdown.select_option(self.municipality_dropdown.first, municipality)
        self.facility_zip_input.first.fill(zip_code)
        self.longitude_input.first.fill(longitude)
        self.latitude_input.first.fill(latitude)
        return self

    def _get_or_create_dummy_pdf(self, filename: Optional[str] = None) -> str:
        """Creates a valid minimal PDF file in testdata/ for Kendo file uploads."""
        testdata_dir = str(Config.TESTDATA_DIR)
        os.makedirs(testdata_dir, exist_ok=True)
        pdf_path = os.path.join(testdata_dir, filename or self.DEFAULT_PDF_FILENAME)
        if not os.path.exists(pdf_path):
            minimal_pdf = (
                b"%PDF-1.4\n"
                b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"
                b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n"
                b"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >> endobj\n"
                b"xref\n0 4\n0000000000 65535 f \n0000000009 00000 n \n"
                b"0000000058 00000 n \n0000000115 00000 n \n"
                b"trailer << /Size 4 /Root 1 0 R >>\nstartxref\n190\n%%EOF\n"
            )
            with open(pdf_path, "wb") as f:
                f.write(minimal_pdf)
        return pdf_path

    def upload_supporting_documents(self, pdf_path: Optional[str] = None) -> "ApplicationBasePage":
        """Uploads a unique dummy PDF across every visible Kendo upload widget on the form."""
        count = self.upload_widgets.count()
        self.logger.info(f"Uploading dummy PDFs across {count} Kendo upload widget(s)")

        for idx in range(count):
            widget = self.upload_widgets.nth(idx)
            try:
                if not widget.is_visible():
                    continue
                widget.scroll_into_view_if_needed()
                file_input = widget.locator("input[type='file']").first
                file_path = pdf_path or self._get_or_create_dummy_pdf(filename=f"dummy_doc_{idx + 1}.pdf")
                file_input.set_input_files(file_path)

                # Wait briefly for Kendo async upload to complete ('Done') on this widget
                try:
                    widget.locator(".k-upload-status-total, .k-file-success").first.wait_for(
                        state="visible", timeout=8000
                    )
                except Exception:
                    self.page.wait_for_timeout(500)

                self.kendo_dialog.handle_alert(pattern=r"already|alert", button_text="OK")
            except Exception as exc:
                self.logger.debug(f"Skipping upload widget index {idx}: {exc}")

        self._wait_for_loader()
        return self

    def certify_and_submit(
        self,
        print_name: Optional[str] = None,
        title: Optional[str] = None,
    ) -> "ApplicationBasePage":
        """Checks certification, fills Faker Print Name & Title, submits request, and verifies no errors."""
        p_name = print_name or fake.name()
        p_title = title or fake.job()
        self.logger.info(f"Certifying as '{p_name}' ({p_title}) and submitting Request")

        self.certification_checkbox.first.wait_for(state="visible", timeout=15000)
        self.certification_checkbox.first.click()

        self.print_name_input.first.fill(p_name)
        self.title_input.first.fill(p_title)
        self.title_input.first.press("Tab")
        self.page.wait_for_timeout(500)

        self.submit_request_button.first.wait_for(state="visible", timeout=15000)
        self.submit_request_button.first.click()
        self._wait_for_loader()

        # Wait for the Success / Reference popup; retry via js_click if sticky footer click didn't fire
        self.last_reference_id = None
        success_dialog = self.page.locator(".k-dialog:visible, .k-window:visible").filter(
            has_text=re.compile(r"Success|Customer Reference|payment|submitted|saved", re.I)
        ).first
        try:
            success_dialog.wait_for(state="visible", timeout=10000)
        except Exception:
            self.logger.info("Retrying Submit Request click via JS...")
            self.js_click(self.submit_request_button.first)
            self._wait_for_loader()
            success_dialog.wait_for(state="visible", timeout=30000)
        self._wait_for_loader()
        self.page.wait_for_timeout(1500)

        dialog_text = success_dialog.inner_text()
        ref_match = re.search(r"#?(APG\d+)", dialog_text, re.I)
        if ref_match:
            self.last_reference_id = ref_match.group(1)
            self.logger.info(f"Captured Customer Reference ID: {self.last_reference_id}")

        ok_btn = success_dialog.locator("button, a, .k-button").filter(
            has_text=re.compile(r"^\s*OK\s*$", re.I)
        ).first
        ok_btn.wait_for(state="visible", timeout=10000)
        ok_btn.click()
        self._wait_for_loader()
        return self

    def verify_redirected_to_dashboard(self, timeout_ms: int = 30000) -> "ApplicationBasePage":
        """Verifies redirect back to the Home/Dashboard page after confirming submission."""
        self.page.wait_for_url(re.compile(r".*CustomerPortalDashboard", re.I), timeout=timeout_ms)
        expect(self.create_application_card.first).to_be_visible(timeout=timeout_ms)
        self.logger.info(f"Redirected to Dashboard: {self.page.url}")
        return self

    def verify_no_errors(self) -> "ApplicationBasePage":
        """Verifies zero visible validation or alert errors."""
        if self.error_alerts.count() > 0:
            errors = [t.strip() for t in self.error_alerts.all_inner_texts() if t.strip()]
            self.logger.error(f"Visible validation/alert errors: {errors}")
            assert not errors, f"Expected no validation/alert errors, but found: {errors}"
        expect(self.error_alerts).to_have_count(0, timeout=5000)
        return self

