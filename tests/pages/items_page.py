import re

from playwright.sync_api import Page, expect


class ItemsPage:
    def __init__(self, page: Page):
        self.page = page

    def open(self):
        self.page.locator('[data-test="secretsAndKeys"]').click()
        expect(self.page).to_have_url(re.compile(r".*/items(?:\?.*)?$"))
        expect(self.page.locator('[data-test="new-item-button"]')).to_be_visible()

    def start_static_secret(self):
        self.page.locator('[data-test="new-item-button"]').click()
        self.page.get_by_role("button", name="Static Secret", exact=True).click()
        expect(self.page).to_have_url(re.compile(r".*/items/create/static-secret"))

    def expect_secret_listed(self, secret_name: str):
        expect(self.page.get_by_role("gridcell", name=secret_name, exact=True)).to_be_visible()

    def expect_secret_absent(self, secret_name: str):
        expect(self.page.get_by_role("gridcell", name=secret_name, exact=True)).to_have_count(0)
