"""Small Akeyless API client used to check and purge secrets created in the UI."""

import os
import sys

import akeyless


def load_env(path=".env"):
    if not os.path.exists(path):
        return
    with open(path, encoding="utf-8") as handle:
        for raw in handle:
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, value = line.split("=", 1)
            os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


def require(name):
    value = os.environ.get(name, "").strip()
    if not value:
        sys.exit(f"Set {name} in .env (see .env.example).")
    return value


def client():
    configuration = akeyless.Configuration(
        host=os.environ.get("AKEYLESS_API_URL", "https://api.akeyless.io")
    )
    return akeyless.V2Api(akeyless.ApiClient(configuration))


def authenticate(api):
    response = api.auth(
        akeyless.Auth(
            access_id=require("AKEYLESS_ACCESS_ID"),
            access_key=require("AKEYLESS_ACCESS_KEY"),
        )
    )
    if not response.token:
        sys.exit("Akeyless auth succeeded but returned an empty token.")
    return response.token
