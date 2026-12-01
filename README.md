# Akeyless console UI automation

Playwright tests for the Akeyless SaaS console. They sign in with an API key, create a static secret under the candidate folder, check it in the UI and through the API, delete it in the UI, and purge it so it does not stay in the recovery window.

A second test opens the same form and chooses a parent folder the API key is not allowed to use. It asserts the console rejects that location and does not create an item.

## What the code is

| Path | Role |
| --- | --- |
| `tests/test_static_secret.py` | The two tests, with Allure feature, story, severity, and steps |
| `tests/pages/` | Page objects. One class per screen |
| `tests/conftest.py` | Env loading, API login, browser window, video, Allure attachments |
| `tests/client.py` | API key auth and the Akeyless client used for the second check and the purge |
| `tests/second_check.py` | Optional API or CLI read of the value created in the UI |
| `tests/cleanup.py` | `delete_immediately` so a failed UI step cannot leave the secret behind |
| `tests/highlight.py` | Red box around the locator in use. Installed only for headed runs |
| `docker-compose.yml` | Headless run in Docker, with Allure results written back to the host |

Locators use the console `data-test` attributes (`accessId`, `name`, `location`, `value-field`, `deleteBtn`, and so on). Buttons that have no `data-test` use the accessible name, for example `Static Secret`.

GitHub login is not automated. It needs a person to approve the GitHub session. The suite uses Access ID and Access Key from `.env`.

The secret value is checked, then only its length is written into the Allure report. The access key is never attached.

## Optional second check

The UI test is the main check. After the secret appears in the console, the same test can read the value again. The default is the Python API. The value itself is not written to the report.

```bash
pytest --second-check=api
pytest --second-check=cli
pytest --second-check=off
```

`cli` runs `akeyless get-secret-value` with the short-lived token from the API login. The access key is not put on the command line. The `akeyless` binary must be on `PATH`. `off` leaves the test as a UI check only. Docker Compose uses the default, which is `api`.

## Setup

```bash
cd akeyless_hw_playwright_section
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
playwright install chromium
```

`.env` is already filled for this lab. It is gitignored. On another machine, copy `.env.example` to `.env` and set:

| Variable | Meaning |
| --- | --- |
| `AKEYLESS_ACCESS_ID` | Access ID of the API key auth method |
| `AKEYLESS_ACCESS_KEY` | Access key shown once when the auth method was created |
| `AKEYLESS_STATIC_SECRET` | Full path of an existing secret in your folder. The tests use the parent folder as the place where new secrets may be created |

Allure CLI is separate from the Python package. On a Mac: `brew install allure`.

## Headless

This is the default. No browser window opens. Use it for a quiet local run or for CI.

```bash
source .venv/bin/activate
pytest
```

Leave off `--headed`. That flag is what opens the window.

## Headed

Opens a maximized browser and draws a red box around each locator the step uses.

```bash
source .venv/bin/activate
pytest --headed
```

Record the run as well. Playwright writes WebM and attaches that video to Allure. A headed run draws a red box around each locator before the step uses it.

```bash
pytest --headed --video=on
```

Videos land in `test-results/<test-name>/`.

Keep the trace when a test fails:

```bash
pytest --headed --tracing=retain-on-failure
```

## Allure report

Every pytest command above already writes raw results to `allure-results/` because `pytest.ini` contains `--alluredir=allure-results`.

Build and open the HTML report:

```bash
allure generate allure-results --clean -o allure-report
allure open allure-report
```

`allure open` serves the report in a browser. The report shows the feature, story, severity, steps, token length, secret path, and secret length. On failure it also has a full-page screenshot. A video is attached only when you passed `--video=on` or `--video=retain-on-failure`.

Regenerate after a new run. `--clean` replaces the previous HTML report.

## Docker Compose

The container runs the same suite headless. Chromium is installed in the image. The access key is read from `.env` at run time and is not copied into the image.

```bash
docker compose build
docker compose run --rm playwright
```

Allure results and videos are written to `./allure-results` and `./test-results` on the host. Open the report on the host:

```bash
allure generate allure-results --clean -o allure-report
allure open allure-report
```

Headed mode needs a desktop, so it stays a local `pytest --headed` command. Docker Compose is the headless run.

## Cleanup

`test_create_static_secret_then_delete_it` types the secret name into the console delete dialog and waits for "Successfully deleted secret". The console delete is a soft delete. The `secret_spec` fixture then calls the API with `delete_immediately`, including when the test fails after the secret was created. The negative test never clicks Finish, so it does not create an item.
