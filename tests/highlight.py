"""Draw a red box around the locator Playwright is about to use.

Installed only for headed runs, so a demo and its video show which control the step touched.
"""

import playwright.sync_api as sync_api
from playwright.sync_api import Locator

_PAUSE_MS = 350
_original_expect = sync_api.expect


def _outline(locator: Locator) -> None:
    try:
        box = locator.bounding_box(timeout=800)
    except Exception:
        return
    if not box or box["width"] <= 0 or box["height"] <= 0:
        return
    locator.page.evaluate(
        """(box) => {
            const id = "pw-locator-box";
            let layer = document.getElementById(id);
            if (!layer) {
                layer = document.createElement("div");
                layer.id = id;
                layer.style.position = "fixed";
                layer.style.zIndex = "2147483647";
                layer.style.pointerEvents = "none";
                layer.style.border = "3px solid #e10600";
                layer.style.boxSizing = "border-box";
                layer.style.background = "rgba(225, 6, 0, 0.12)";
                document.documentElement.appendChild(layer);
            }
            layer.style.left = box.x + "px";
            layer.style.top = box.y + "px";
            layer.style.width = box.width + "px";
            layer.style.height = box.height + "px";
            layer.style.display = "block";
        }""",
        box,
    )
    locator.page.wait_for_timeout(_PAUSE_MS)


def _wrap(method_name: str):
    original = getattr(Locator, method_name)

    def wrapped(self, *args, **kwargs):
        _outline(self)
        return original(self, *args, **kwargs)

    wrapped.__name__ = method_name
    return wrapped


_installed = False


def install() -> None:
    global _installed
    if _installed:
        return
    _installed = True
    for method_name in (
        "click",
        "dblclick",
        "fill",
        "press",
        "press_sequentially",
        "check",
        "uncheck",
        "hover",
        "focus",
        "select_option",
    ):
        setattr(Locator, method_name, _wrap(method_name))

    def expect(actual, message=None):
        if isinstance(actual, Locator):
            _outline(actual)
        if message is None:
            return _original_expect(actual)
        return _original_expect(actual, message)

    sync_api.expect = expect
