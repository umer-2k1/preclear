"""Browser agent: submits a prior auth on a payer portal with Playwright (SPEC-009, D-025).

DOM-based: fields are found by their visible <label> text, buttons by their name. No vision model.
Each step moves a drawn cursor to the element and saves a screenshot, so a person can replay it.
"""

import asyncio
from collections.abc import Callable
from pathlib import Path
from typing import Any

from playwright.async_api import Locator, Page, async_playwright

from app.config import get_settings

# A visible cursor drawn into every page (the real mouse is not in headless screenshots).
CURSOR_JS = """
(() => {
  const add = () => {
    if (document.getElementById('__agent_cursor')) return;
    const c = document.createElement('div');
    c.id = '__agent_cursor';
    c.innerHTML = '<svg width="22" height="22" viewBox="0 0 22 22"><path d="M3 2l14 7-6 2-2 6z" fill="#0f766e" stroke="#fff" stroke-width="1.5"/></svg><span>Preclear agent</span>';
    c.style.cssText = 'position:fixed;left:40px;top:40px;z-index:2147483647;pointer-events:none;display:flex;gap:2px;align-items:flex-start;transition:left .25s,top .25s;font:600 11px system-ui';
    c.querySelector('span').style.cssText = 'background:#0f766e;color:#fff;border-radius:4px;padding:1px 6px;margin-top:14px';
    document.body.appendChild(c);
  };
  window.__agentCursor = (x, y) => { add(); const c = document.getElementById('__agent_cursor'); c.style.left = x + 'px'; c.style.top = y + 'px'; };
  document.addEventListener('DOMContentLoaded', add);
})();
"""

Step = dict[str, Any]
# Sends a live event (name, data) to the case page (SPEC-015). None: no one watches, run at full speed.
Live = Callable[[str, dict[str, Any]], None]

# Pause after each step while someone may watch, so a person can follow.
WATCH_PAUSE_MS = 450


class PortalError(RuntimeError):
    pass


class _Recorder:
    def __init__(self, page: Page, folder: Path, url_prefix: str, on_step: Callable[[Step], None] | None,
                 live: Live | None = None):
        self.page, self.folder, self.url_prefix, self.on_step, self.live = page, folder, url_prefix, on_step, live
        self.steps: list[Step] = []

    async def _point(self, loc: Locator) -> None:
        await loc.scroll_into_view_if_needed()
        box = await loc.bounding_box()
        if box:
            await self.page.evaluate("([x, y]) => window.__agentCursor(x, y)",
                                     [box["x"] + min(24, box["width"] / 2), box["y"] + box["height"] / 2])
            await self.page.wait_for_timeout(280)  # let the cursor glide before the shot

    async def shot(self, action: str, target: str, value: str | None = None) -> Step:
        n = len(self.steps) + 1
        name = f"{n:02d}.png"
        await self.page.screenshot(path=self.folder / name)
        step = {"n": n, "action": action, "target": target, "value": value, "url": self.page.url,
                "screenshot": f"{self.url_prefix}/{name}"}
        self.steps.append(step)
        if self.on_step:
            self.on_step(step)
        if self.live:
            self.live("browser_step", step)
            await self.page.wait_for_timeout(WATCH_PAUSE_MS)
        return step

    async def fill(self, label: str, value: str, secret: bool = False) -> None:
        loc = self.page.get_by_label(label, exact=True)
        await self._point(loc)
        if self.live:  # type like a person, so the live view shows each character
            await loc.fill("")
            await loc.press_sequentially(value, delay=35 if len(value) < 60 else 8)
        else:
            await loc.fill(value)
        await self.shot("type", label, "••••••" if secret else value[:120])

    async def click(self, role: str, name: str) -> None:
        loc = self.page.get_by_role(role, name=name)  # type: ignore[arg-type]
        await self._point(loc)
        await self.shot("click", name)
        await loc.click()
        await self.page.wait_for_load_state()


async def _stream_video(page: Page, live: Live) -> None:
    """Send the Chromium screencast (JPEG frames over CDP) and each new address to the live channel."""
    cdp = await page.context.new_cdp_session(page)

    async def frame(p: dict[str, Any]) -> None:
        live("browser_frame", {"data": p["data"]})
        try:
            await cdp.send("Page.screencastFrameAck", {"sessionId": p["sessionId"]})
        except Exception:  # noqa: BLE001 - the page closed between frames
            pass

    cdp.on("Page.screencastFrame", lambda p: asyncio.ensure_future(frame(p)))
    page.on("framenavigated", lambda f: live("browser_url", {"url": f.url}) if f == page.main_frame else None)
    await cdp.send("Page.startScreencast", {"format": "jpeg", "quality": 70, "maxWidth": 1100, "maxHeight": 820})


async def submit_on_portal(form: list[tuple[str, str]], folder: Path, url_prefix: str,
                           on_step: Callable[[Step], None] | None = None,
                           live: Live | None = None) -> tuple[dict[str, Any], list[Step]]:
    """Sign in, fill the request form, submit, read the reference and decision. Returns (result, steps)."""
    s = get_settings()
    folder.mkdir(parents=True, exist_ok=True)
    async with async_playwright() as pw:
        # --no-sandbox and --disable-dev-shm-usage: Chromium's own sandbox needs privileges most
        # containers (including Render's) don't grant, and /dev/shm is tiny there by default;
        # without these it hangs at launch instead of raising, so no screenshot or error ever lands.
        browser = await pw.chromium.launch(args=["--no-sandbox", "--disable-dev-shm-usage", "--disable-gpu"])
        try:
            ctx = await browser.new_context(viewport={"width": 1100, "height": 820})
            await ctx.add_init_script(CURSOR_JS)
            page = await ctx.new_page()
            rec = _Recorder(page, folder, url_prefix, on_step, live)
            if live:
                await _stream_video(page, live)
            await page.goto(f"{s.portal_base_url}/northwind/login")
            await rec.shot("open", "Provider sign in")
            await rec.fill("User ID", s.portal_user)
            await rec.fill("Password", s.portal_password, secret=True)
            await rec.click("button", "Sign in")
            if "/login" in page.url:
                raise PortalError("portal sign in failed")
            await rec.click("link", "New prior authorization")
            for label, value in form:
                await rec.fill(label, value)
            await rec.click("button", "Submit request")
            err = page.locator(".err")
            if await err.count():
                raise PortalError(f"portal refused the form: {await err.inner_text()}")
            decision = page.locator("#decision")
            await rec._point(decision)
            result = {"ref": await page.locator("#ref").inner_text(),
                      "code": await decision.get_attribute("data-code"),
                      "display": await decision.inner_text(), "url": page.url}
            reason = page.locator("tr:has(th:text-is('Reason')) td")
            result["reason"] = await reason.inner_text() if await reason.count() else None
            await rec.shot("read", "Decision", f"{result['ref']} · {result['display']}")
            return result, rec.steps
        finally:
            await browser.close()
