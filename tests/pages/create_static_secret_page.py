from playwright.sync_api import Page, expect


class CreateStaticSecretPage:
    def __init__(self, page: Page):
        self.page = page
        self.name = page.locator('[data-test="name"]')
        self.location = page.locator('[data-test="location"] input')
        self.value = page.locator('[data-test="value-field"]')
        self.finish = page.locator('[data-test="testCreateItemDialogApproveButton"]')
        self.cancel = page.get_by_role("button", name="Cancel", exact=True)

    def fill_basics(self, name: str, value: str):
        self.name.fill(name)
        self.value.fill(value)

    def choose_folder(self, folder: str):
        """Pick the folder option. The same text without a trailing slash is a different option."""
        folder = folder if folder.endswith("/") else f"{folder}/"
        self.location.click()
        self.location.fill("")
        self.location.press_sequentially(folder, delay=20)
        self.page.get_by_role("option", name=folder, exact=True).click()
        expect(self.location).to_have_value(folder)
        expect(
            self.page.get_by_text("You are not authorized to create Items at this location")
        ).to_be_hidden()

    def choose_unauthorized_path(self, path: str):
        self.location.click()
        self.location.fill("")
        self.location.press_sequentially(path, delay=20)
        self.page.get_by_role("option", name=path, exact=True).click()
        expect(
            self.page.get_by_text("You are not authorized to create Items at this location")
        ).to_be_visible()

    def submit(self):
        expect(self.finish).to_be_enabled()
        self.finish.click()
