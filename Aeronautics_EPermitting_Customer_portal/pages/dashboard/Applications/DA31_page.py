import re
from playwright.sync_api import Page
from pages.dashboard.Applications.application_base_page import ApplicationBasePage, fake


class DA31Page(ApplicationBasePage):
    """
    Page Object Model for Aeronautics E-Permitting - DA-31 Creation or Expansion.
    Inherits shared listing, hardcoded NJ location/GIS constants, smart fill helpers,
    PDF uploads, and certification/submission from ApplicationBasePage; delegates all
    Kendo UI interactions to self.kendo_dropdown, self.kendo_masked, and self.kendo_dialog.
    """

    def __init__(self, page: Page):
        super().__init__(page)

        # Trigger & Core Sections
        self.da31_card_text = page.get_by_text("DA-31 Creation or Expansion", exact=False)
        self.apply_da31_button = page.locator("#Apply_DA31")
        self.form_scroll = page.locator(".rulis-cp-app-form-scroll")
        self.property_div = page.locator("#div_DA31InformationRegardingPropertyPV")
        self.experts_div = page.locator("#div_DA31InformationExpertsDetails")

        # Narrative & Radios
        self.narrative_input = page.locator("#NarrativeDescription")
        self.yes_radios = page.get_by_text("Yes", exact=True)

        # Property Information
        self.street_address_input = page.locator("#StreetAddressOfTheProperty")
        self.intersection_1_input = page.locator("#IntersectionStreet1")
        self.intersection_2_input = page.locator("#IntersectionStreet2")
        self.tax_block_input = page.locator("#TaxMapBlockNumbers")
        self.tax_lot_input = page.locator("#TaxMapLotNumbers")
        self.zoning_input = page.locator("#ZoningOfArea")
        self.dimensions_input = page.locator("#DimensionsProperty")
        self.property_checkboxes = self.property_div.locator(".k-checkbox-label")
        self.airport_name_input = page.locator("#AirportNameNearOrAdjacentTo")
        self.property_county_dropdown = self.property_div.locator("span.k-widget.k-dropdown:visible")
        self.proposed_municipality_input = page.locator("#MunicipalityOfProposedDevelopment")

        # Add New Expert Modal
        self.add_expert_button = page.get_by_role("button", name=re.compile(r"Add New Expert", re.I))
        self.expert_type_dropdown = self.experts_div.locator("span.k-widget.k-dropdown:visible")
        self.expert_first_name = page.locator("#pocfname")
        self.expert_last_name = page.locator("#poclname")
        self.expert_email = page.locator("#Email")
        self.expert_phone = page.locator("#comphone")
        self.expert_address1 = page.locator("#AddressLine1")
        self.expert_municipality = page.locator("#Municipality")
        self.expert_zip = page.locator("#zipCode")

    def open_da31_application(self) -> "DA31Page":
        """Navigates to Applications Listing, verifies DA-31 card, and clicks #Apply_DA31."""
        self.open_applications_listing()
        self.da31_card_text.first.wait_for(state="visible", timeout=15000)
        self.apply_da31_button.first.wait_for(state="visible", timeout=15000)
        self.apply_da31_button.first.click()
        self._wait_for_loader()
        self.form_scroll.first.wait_for(state="visible", timeout=30000)
        self.narrative_input.first.wait_for(state="visible", timeout=20000)
        self._wait_for_loader()
        return self

    def fill_narrative_and_property_details(self) -> "DA31Page":
        """Fills Narrative, Yes radios, hardcoded NJ property/GIS details, County, and checkboxes."""
        self.logger.info("Filling DA-31 Narrative & Property details")
        self.fill_if_empty(self.narrative_input, fake.sentence(nb_words=8))

        for idx in (0, 1, 2):
            if self.yes_radios.count() > idx and self.yes_radios.nth(idx).is_visible():
                self.yes_radios.nth(idx).scroll_into_view_if_needed()
                self.yes_radios.nth(idx).click(force=True)
                self.page.wait_for_timeout(150)

        self.fill_if_empty(self.street_address_input, self.DEFAULT_ADDRESS)
        self.fill_if_empty(self.intersection_1_input, fake.street_name())
        self.fill_if_empty(self.intersection_2_input, fake.street_name())
        self.fill_if_empty(self.tax_block_input, fake.numerify("###"))
        self.fill_if_empty(self.tax_lot_input, fake.numerify("####"))
        self.fill_if_empty(self.zoning_input, fake.bothify("Z-##"))
        self.fill_if_empty(self.dimensions_input, str(fake.random_int(500, 5000)))

        for idx in (0, 1):
            if self.property_checkboxes.count() > idx and self.property_checkboxes.nth(idx).is_visible():
                self.property_checkboxes.nth(idx).scroll_into_view_if_needed()
                self.property_checkboxes.nth(idx).click(force=True)

        self.fill_if_empty(self.airport_name_input, f"{fake.company()} Airport")

        if self.property_county_dropdown.count() > 0 and self.property_county_dropdown.first.is_visible():
            if not self.kendo_dropdown.select_option(self.property_county_dropdown.first, self.DEFAULT_COUNTY):
                self.kendo_dropdown.select_first_visible_option(self.property_county_dropdown.first)
            self._wait_for_loader()

        self.fill_if_empty(self.longitude_input, self.DEFAULT_LONGITUDE)
        self.fill_if_empty(self.latitude_input, self.DEFAULT_LATITUDE)
        self.fill_if_empty(self.proposed_municipality_input, self.DEFAULT_MUNICIPALITY)
        return self

    def add_expert_details(self) -> "DA31Page":
        """Opens Add New Expert modal, selects 1st Expert Type, fills Faker details, and saves."""
        self.logger.info("Adding Expert record on DA-31 form")
        self.add_expert_button.first.scroll_into_view_if_needed()
        self.add_expert_button.first.wait_for(state="visible", timeout=15000)
        self.add_expert_button.first.click()
        self._wait_for_loader()
        self.experts_div.first.wait_for(state="visible", timeout=15000)

        if self.expert_type_dropdown.count() > 0 and self.expert_type_dropdown.first.is_visible():
            self.kendo_dropdown.select_first_visible_option(self.expert_type_dropdown.first)
            self._wait_for_loader()

        self.fill_if_empty(self.expert_first_name, fake.first_name())
        self.fill_if_empty(self.expert_last_name, fake.last_name())
        self.fill_if_empty(self.expert_email, fake.email(), is_email=True)
        self.kendo_masked.fill(self.expert_phone, fake.numerify("973555####"), only_if_empty=True)
        self.fill_if_empty(self.expert_address1, self.DEFAULT_ADDRESS)
        self.fill_if_empty(self.expert_municipality, self.DEFAULT_MUNICIPALITY)
        self.fill_if_empty(self.expert_zip, self.DEFAULT_ZIP_CODE)

        self.kendo_dialog.save_modal()
        self._wait_for_loader()
        return self

