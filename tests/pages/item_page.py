from playwright.sync_api import Page, expect


class ItemPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.locator('[data-test="details-header-item-name"]')

    def expect_created(self, secret_name: str):
        expect(self.page.get_by_text("Successfully created item")).to_be_visible()
        expect(self.title).to_have_text(secret_name)

    def delete(self, secret_name: str):
        self.page.locator('[data-test="deleteBtn"]').click()
        dialog = self.page.locator('[data-test="test-remove-itemName"]')
        expect(dialog).to_be_visible()
        expect(self.page.locator('[data-test="item-name-for-delete"]')).to_have_text(secret_name)
        dialog.locator("input").fill(secret_name)
        self.page.locator('[data-test="saveBtn"]').click()
        expect(self.page.get_by_text("Successfully deleted secret")).to_be_visible()
