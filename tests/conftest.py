import os
import subprocess
from pathlib import Path
from uuid import uuid4

import allure
import pytest
from playwright.sync_api import expect
from slugify import slugify

from tests.cleanup import purge_secret
from tests.client import authenticate, client, load_env


def pytest_addoption(parser):
    parser.addoption(
        "--second-check",
        choices=("api", "cli", "off"),
        default="api",
        help="After the UI creates the secret, read it again with the API, the CLI, or not at all.",
    )


def pytest_configure(config):
    if config.getoption("--headed"):
        from tests.highlight import install

        install()


def _to_mp4(webm: Path) -> Path | None:
    mp4 = webm.with_suffix(".mp4")
    ffmpeg = "/opt/homebrew/bin/ffmpeg"
    if not Path(ffmpeg).exists():
        ffmpeg = "ffmpeg"
    result = subprocess.run(
        [
            ffmpeg,
            "-y",
            "-i",
            str(webm),
            "-c:v",
            "libx264",
            "-pix_fmt",
            "yuv420p",
            "-movflags",
            "+faststart",
            "-an",
            str(mp4),
        ],
        capture_output=True,
    )
    if result.returncode != 0 or not mp4.exists():
        return None
    return mp4


def _screen_size():
    try:
        raw = subprocess.check_output(
            ["osascript", "-e", 'tell application "Finder" to get bounds of window of desktop'],
            text=True,
        ).strip()
        left, top, right, bottom = [int(part.strip()) for part in raw.split(",")]
        width, height = right - left, bottom - top
        if width > 0 and height > 0:
            return {"width": width, "height": height}
    except (OSError, ValueError, subprocess.CalledProcessError):
        pass
    return {"width": 1440, "height": 900}


@pytest.fixture(scope="session", autouse=True)
def load_lab_env():
    load_env()


@pytest.fixture(scope="session")
def api():
    return client()


@pytest.fixture(scope="session")
def akeyless_token(api):
    with allure.step("Authenticate to Akeyless with the API key"):
        token = authenticate(api)
    assert token
    allure.attach(str(len(token)), name="token length", attachment_type=allure.attachment_type.TEXT)
    return token


@pytest.fixture(scope="session")
def browser_type_launch_args(pytestconfig):
    launch_options = {}
    if pytestconfig.getoption("--headed"):
        size = _screen_size()
        launch_options["headless"] = False
        launch_options["args"] = [
            "--start-maximized",
            f"--window-size={size['width']},{size['height']}",
            "--window-position=0,0",
        ]
    channel = pytestconfig.getoption("--browser-channel")
    if channel:
        launch_options["channel"] = channel
    slowmo = pytestconfig.getoption("--slowmo")
    if slowmo:
        launch_options["slow_mo"] = slowmo
    return launch_options


@pytest.fixture(scope="session")
def browser_context_args(pytestconfig, _pw_artifacts_folder):
    if pytestconfig.getoption("--headed"):
        context_args = {"no_viewport": True}
        video_size = _screen_size()
    else:
        context_args = {"viewport": {"width": 1440, "height": 900}}
        video_size = {"width": 1440, "height": 900}
    if pytestconfig.getoption("--video") in ("on", "retain-on-failure"):
        context_args["record_video_dir"] = _pw_artifacts_folder.name
        context_args["record_video_size"] = video_size
    return context_args


@pytest.fixture(scope="session", autouse=True)
def _data_test_attribute(playwright):
    playwright.selectors.set_test_id_attribute("data-test")
    expect.set_options(timeout=20_000)


@pytest.fixture
def console(page):
    from tests.pages.login_page import LoginPage

    page.set_default_timeout(20_000)
    login = LoginPage(page)
    with allure.step("Sign in to the Akeyless console with the API key"):
        login.open()
        login.sign_in(os.environ["AKEYLESS_ACCESS_ID"], os.environ["AKEYLESS_ACCESS_KEY"])
    return page


@pytest.fixture
def secret_spec(request, api, akeyless_token):
    prefix = getattr(request, "param", "PlaywrightSecret")
    name = f"{prefix}-{uuid4().hex[:8]}"
    folder = os.environ["AKEYLESS_STATIC_SECRET"].rsplit("/", 1)[0]
    path = f"{folder}/{name}"
    spec = {
        "name": name,
        "path": path,
        "folder": f"{folder}/",
        "value": "ui-automation-value",
    }
    yield spec
    purge_secret(api, akeyless_token, path)


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page is not None:
            try:
                allure.attach(
                    page.screenshot(full_page=True),
                    name="failure screenshot",
                    attachment_type=allure.attachment_type.PNG,
                )
            except Exception:
                pass
    if report.when != "teardown":
        return
    video = Path("test-results") / slugify(item.nodeid) / "video.webm"
    if not video.exists():
        return
    mp4 = _to_mp4(video)
    if mp4 is None:
        allure.attach(video.read_bytes(), name="recording", attachment_type=allure.attachment_type.WEBM)
        return
    allure.attach(mp4.read_bytes(), name="recording", attachment_type=allure.attachment_type.MP4)
