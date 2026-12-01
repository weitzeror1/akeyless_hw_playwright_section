"""Optional check that the value stored by the UI matches what Akeyless returns.

The UI test is the main check. This step reads the same secret again, either
with the Python API or with the Akeyless CLI. The access key is not passed on
the command line. The CLI receives the short-lived token from the API login.
"""

import shutil
import subprocess

import allure
import pytest

import akeyless


def verify_secret_value(mode: str, api, token: str, path: str, expected: str):
    if mode == "off":
        allure.attach("off", name="second check", attachment_type=allure.attachment_type.TEXT)
        return
    if mode == "cli":
        value = _read_with_cli(path, token)
        source = "CLI"
    else:
        result = api.get_secret_value(akeyless.GetSecretValue(names=[path], token=token))
        value = result.get(path)
        source = "API"
    assert value == expected
    allure.attach(
        f"{source} value length={len(str(value))}",
        name="second check",
        attachment_type=allure.attachment_type.TEXT,
    )


def _read_with_cli(path: str, token: str) -> str:
    binary = shutil.which("akeyless")
    if not binary:
        pytest.skip("akeyless CLI is not installed")
    result = subprocess.run(
        [binary, "get-secret-value", "--name", path, "--token", token],
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode != 0:
        detail = result.stderr.strip() or f"exit {result.returncode}"
        raise AssertionError(f"akeyless get-secret-value failed: {detail}")
    return result.stdout.strip()
