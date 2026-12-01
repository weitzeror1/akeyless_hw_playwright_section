"""Create a static secret in the Akeyless console and delete it again.

Auth is the API key from .env (Access ID + Access Key on the console login page).
GitHub OIDC is a manual login and is not automated.

Each run uses a unique name. The test deletes the secret in the UI, then the
secret_spec fixture purges it with the API so a failed UI step cannot leave it behind.
The secret value is asserted, and only its length is written to the Allure report.
"""

import os

import allure
import pytest

import akeyless
from tests.pages.create_static_secret_page import CreateStaticSecretPage
from tests.pages.item_page import ItemPage
from tests.pages.items_page import ItemsPage


@allure.feature("Akeyless console")
@allure.story("Static secret")
@allure.severity(allure.severity_level.BLOCKER)
@pytest.mark.ui
@pytest.mark.parametrize("secret_spec", ["PlaywrightSecret"], indirect=True)
def test_create_static_secret_then_delete_it(console, secret_spec, api, akeyless_token):
    items = ItemsPage(console)
    form = CreateStaticSecretPage(console)
    item = ItemPage(console)

    with allure.step("Open Items and start a static secret"):
        items.open()
        items.start_static_secret()

    with allure.step(f"Create {secret_spec['name']} in the candidate folder"):
        form.fill_basics(secret_spec["name"], secret_spec["value"])
        form.choose_folder(secret_spec["folder"])
        form.submit()
        item.expect_created(secret_spec["name"])
        items.expect_secret_listed(secret_spec["name"])
        allure.attach(secret_spec["path"], name="secret path", attachment_type=allure.attachment_type.TEXT)

    with allure.step("Read the new secret through the API"):
        result = api.get_secret_value(
            akeyless.GetSecretValue(names=[secret_spec["path"]], token=akeyless_token)
        )
        assert result.get(secret_spec["path"]) == secret_spec["value"]
        allure.attach(
            f"value length={len(secret_spec['value'])}",
            name="static secret",
            attachment_type=allure.attachment_type.TEXT,
        )

    with allure.step("Delete the secret in the console"):
        item.delete(secret_spec["name"])
        items.expect_secret_absent(secret_spec["name"])

    with allure.step("Confirm the API can no longer read it"):
        with pytest.raises(akeyless.ApiException) as caught:
            api.get_secret_value(
                akeyless.GetSecretValue(names=[secret_spec["path"]], token=akeyless_token)
            )
        assert caught.value.status in (400, 404)


@allure.feature("Akeyless console")
@allure.story("Static secret")
@allure.severity(allure.severity_level.CRITICAL)
@pytest.mark.ui
def test_static_secret_outside_the_candidate_folder_is_rejected(console):
    folder = os.environ["AKEYLESS_STATIC_SECRET"].rsplit("/", 1)[0]
    parent = folder.rsplit("/", 1)[0] + "/"
    items = ItemsPage(console)
    form = CreateStaticSecretPage(console)

    with allure.step("Open the static secret form"):
        items.open()
        items.start_static_secret()

    with allure.step(f"Choose {parent}, which this API key cannot use"):
        form.fill_basics("PlaywrightRejected", "not-created")
        form.choose_unauthorized_path(parent)

    with allure.step("Leave the form without creating an item"):
        form.cancel.click()
