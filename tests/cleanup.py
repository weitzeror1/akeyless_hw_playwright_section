"""Remove a secret even if the UI only soft-deleted it."""

import allure
import akeyless


def purge_secret(api, token: str, path: str):
    with allure.step(f"Purge {path}"):
        try:
            api.delete_item(
                akeyless.DeleteItem(
                    name=path,
                    token=token,
                    delete_immediately=True,
                )
            )
        except akeyless.ApiException as exc:
            body = str(exc.body or "")
            if exc.status in (400, 404) and "not found" in body.lower():
                allure.attach(
                    body or str(exc.status),
                    name="already gone",
                    attachment_type=allure.attachment_type.TEXT,
                )
                return
            raise
        allure.attach(path, name="purged path", attachment_type=allure.attachment_type.TEXT)
