"""Akeyless console sign-in.

The console marks controls with data-test. The suite signs in with the API key
from .env. GitHub OIDC needs an interactive browser session, so it is not used here.
"""

import re

from playwright.sync_api import Page, expect


class LoginPage:
    def __init__(self, page: Page):
        self.page = page
        self.access_id = page.locator('[data-test="accessId"]')
        self.access_key = page.locator('[data-test="accessKey"]')
        self.submit = page.locator('[data-test="signIn"]')

    def open(self):
        self.page.goto("https://console.akeyless.io/?auth-type=access-key")
        expect(self.access_id).to_be_visible()

    def sign_in(self, access_id: str, access_key: str):
        self.access_id.fill(access_id)
        self.access_key.fill(access_key)
        self.submit.click()
        expect(self.page).to_have_url(re.compile(r".*/home(?:\?.*)?$"))
