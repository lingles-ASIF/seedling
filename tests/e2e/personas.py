"""Seedling end-user personas: scripted cross-browser / cross-device tests.

Two personas use the page the way real visitors do:

* **desktop**: a mouse and a keyboard, in Chrome, Edge, Firefox (and its
  derivatives), or WebKit (Safari's engine) on Windows, macOS or Linux.
* **mobile**: a finger on a touch screen, on an emulated phone or tablet
  (iPhone, iPad, Pixel, Galaxy), in portrait and landscape.

Each persona runs four groups of use cases:

  G  grow & interact      L  links
  Y  layout & devices     S  speed & reliability

Usage (run from the repository root, after `python3 build.py`):

    python3 tests/e2e/personas.py --persona desktop --browser firefox
    python3 tests/e2e/personas.py --persona desktop --browser chromium --channel msedge
    python3 tests/e2e/personas.py --persona mobile --device "iPhone 15"
    python3 tests/e2e/personas.py ... --out results.json

Exit code 0 only if every use case passes. Waits are always "until an
outcome, up to a limit", never fixed sleeps: CI machines differ in speed.
"""
import argparse, asyncio, json, math, pathlib, platform, re, sys, tempfile, time

from playwright.async_api import async_playwright

ROOT = pathlib.Path(__file__).resolve().parents[2]
VINE = ROOT / "seedling.html"
BIRCH = ROOT / "demos" / "circuit-birch.html"
SETTINGS_RE = re.compile(r'(<script type="application/json" id="seedling-config">)(.*?)(</script>)', re.S)

# Pixel classifiers, matching the page's palette.
COUNT = """(kind) => {
  const c = document.getElementById('c'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
  let n = 0;
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i], g = d[i + 1], b = d[i + 2];
    if (kind === 'green' && g > r + 15 && g > b) n++;
    else if (kind === 'petal' && r > 200 && g < 175 && b < 175 && r - g > 50) n++;
    else if (kind === 'trace' && g > r + 30 && g > b + 8 && g < 140) n++;
  }
  return n;
}"""
VISIBLE_LINKS = "() => [...document.querySelectorAll('.leaf-link')].filter(a => !a.hidden).map(a => a.href)"
INIT = """
  window.__errors = []; window.__csp = [];
  window.addEventListener('error', e => window.__errors.push(String(e.message)));
  window.addEventListener('unhandledrejection', e => window.__errors.push(String(e.reason)));
  document.addEventListener('securitypolicyviolation', e => window.__csp.push(e.violatedDirective + ' ' + e.blockedURI));
"""


def settings(page: pathlib.Path, block: str, out: pathlib.Path) -> str:
    """`page` with a different settings block, written to `out`; a file:// URL."""
    html = page.read_text(encoding="utf-8")
    out.write_text(SETTINGS_RE.sub(lambda m: m.group(1) + block + m.group(3), html, count=1), encoding="utf-8")
    return out.as_uri()


# The centre of a linked leaf that nothing covers (or, if all overlap, the
# topmost link at the first one's centre).
AIM = """() => {
    const vis = [...document.querySelectorAll('.leaf-link')].filter(a => !a.hidden);
    const at = a => { const r = a.getBoundingClientRect(); const x = r.left + r.width / 2, y = r.top + r.height / 2;
                      const top = document.elementFromPoint(x, y); return { x, y, top: top && top.closest('a') }; };
    for (const a of vis) { const p = at(a); if (p.top === a) return { x: p.x, y: p.y, href: a.href, covered: 0 }; }
    const p = at(vis[0]); return { x: p.x, y: p.y, href: p.top ? p.top.href : vis[0].href, covered: 1 }; }"""
# The link under a point right now, if any.
UNDER = """([x, y]) => { const e = document.elementFromPoint(x, y); const a = e && e.closest('a.leaf-link');
    return a ? a.href : null; }"""

class Persona:
    def __init__(self, browser, persona, context_args, tmp):
        self.browser, self.persona, self.ctx_args, self.tmp = browser, persona, context_args, tmp
        self.relaunch = None  # set by main(): starts a fresh browser for retries
        self.results = []
        self.mobile = persona == "mobile"
        # Local pages the links lead to, so navigation is tested offline.
        for k in range(1, 7):
            (tmp / f"target-{k}.html").write_text(
                f"<!doctype html><meta charset=utf-8><title>Target {k}</title><h1>Target {k}</h1>", encoding="utf-8")
        links = ", ".join(f'{{ "href": "target-{k}.html", "label": "Page {k}" }}' for k in range(1, 7))
        self.vine_links = settings(VINE, f'{{ "links": [ {links} ], "persist": true }}', tmp / "vine-links.html")
        self.vine_plain = settings(VINE, '{ "links": [] }', tmp / "vine-plain.html")
        self.birch_links = settings(BIRCH, f'{{ "style": "circuit-birch", "links": [ {links} ], "persist": true }}',
                                    tmp / "birch-links.html")
        hostile = """{ "links": [
          { "href": "javascript:alert(1)", "label": "a" }, { "href": " JaVaScRiPt:alert(2)", "label": "b" },
          { "href": "java\\tscript:alert(3)", "label": "c" }, { "href": "data:text/html,x", "label": "d" },
          { "href": "vbscript:x", "label": "e" }, { "href": "file:///etc/passwd", "label": "f" },
          { "href": "\\u0001javascript:alert(7)", "label": "g" }, { "href": "https://example.com/ok", "label": "ok" },
          { "href": "target-1.html", "label": "relative" }, { "href": "mailto:a@example.com", "label": "mail" } ] }"""
        self.hostile = settings(VINE, hostile, tmp / "hostile.html")

    # ------------------------------------------------------------ helpers

    async def open(self, url, offline=False, **extra):
        ctx = await self.browser.new_context(**{**self.ctx_args, **extra})
        await ctx.add_init_script(INIT)
        if offline:
            # Block every non-file request. (Playwright's offline=True makes
            # WebKit refuse even file:// pages, so it can't be used here.)
            await ctx.route(lambda u: not u.startswith("file:"), lambda route: route.abort("internetdisconnected"))
        requests = []
        ctx.on("request", lambda r: requests.append(r.url) if not r.url.startswith("file:") else None)
        page = await ctx.new_page()
        console = []
        page.on("console", lambda m: console.append(m.text) if m.type == "error" else None)
        page.on("pageerror", lambda e: console.append(str(e)))
        t0 = time.perf_counter()
        await page.goto(url)
        # Ready = the engine is running and has drawn the seed.
        await page.wait_for_function("() => { const c = document.getElementById('c'); return c && c.width > 0 }")
        await page.wait_for_timeout(300)
        page.load_ms = round((time.perf_counter() - t0) * 1000)
        page.console, page.requests = console, requests
        return page

    async def size(self, page):
        return await page.evaluate("() => [innerWidth, innerHeight]")

    async def ground(self, page):
        w, h = await self.size(page)
        return w / 2, min(h * 0.8, h - 60)

    async def point(self, page, x, y, kind="move"):
        """The persona's pointer: a mouse on desktop, a finger on mobile."""
        if not self.mobile:
            await page.mouse.move(x, y)
            return
        ev = {"down": "pointerdown", "move": "pointermove", "up": "pointerup"}[kind]
        await page.evaluate("""([ev, x, y]) => document.getElementById('c').dispatchEvent(new PointerEvent(ev,
            { clientX: x, clientY: y, pointerType: 'touch', isPrimary: true, pointerId: 7, bubbles: true }))""",
                            [ev, x, y])

    async def gesture(self, page, path, delay=22):
        """Drag along `path`: touch down/move/up on mobile, mouse moves on desktop."""
        for k, (x, y) in enumerate(path):
            await self.point(page, x, y, "down" if k == 0 else "move")
            await page.wait_for_timeout(delay)

    async def release(self, page):
        if self.mobile:
            w, h = await self.size(page)
            await self.point(page, w / 2, h / 3, "up")
        else:
            await page.mouse.move(10, -40, steps=3)
            await page.evaluate("document.documentElement.dispatchEvent(new PointerEvent('pointerleave'))")

    async def sweep_path(self, page, n=150, swings=5.0, reach=0.3):
        w, h = await self.size(page)
        _, g = await self.ground(page)
        top = max(h * 0.12, 30)
        return [(w / 2 + w * reach * math.sin(k / n * swings), g - 25 - (g - 25 - top) * k / n) for k in range(n)]

    async def grow(self, page, **kw):
        await self.gesture(page, await self.sweep_path(page, **kw))

    async def wait_count(self, page, kind, done, ms):
        waited = 0
        while True:
            n = await page.evaluate(COUNT, kind)
            if done(n) or waited >= ms:
                return n, waited
            await page.wait_for_timeout(250)
            waited += 250

    async def health(self, page):
        js = await page.evaluate("() => [window.__errors, window.__csp]")
        return page.console + js[0], js[1]

    def record(self, uid, name, ok, detail, flaky=False):
        self.results.append({"id": uid, "use_case": name, "pass": bool(ok), "detail": detail, "flaky": flaky})

    async def attempt(self, fn):
        try:
            return await fn()
        except Exception as e:  # a crash is a failed use case, never a crashed run
            return False, f"{type(e).__name__}: {str(e).splitlines()[0][:200]}"

    async def case(self, uid, name, fn):
        # One retry for hiccups on shared CI machines. A pass on the retry still
        # passes but is marked flaky in the report, so it never goes unnoticed.
        ok, detail = await self.attempt(fn)
        if ok:
            return self.record(uid, name, ok, detail)
        # Retry in a fresh browser: if the retry passes, the browser had gone bad
        # during the long run; if it fails again, the problem is the page.
        fresh = ""
        if self.relaunch:
            try:
                await self.browser.close()
            except Exception:
                pass
            self.browser, fresh = await self.relaunch(), " in a fresh browser"
        ok2, detail2 = await self.attempt(fn)
        self.record(uid, name, ok2, f"{detail2} (first try failed: {detail}; passed on retry{fresh})" if ok2
                    else f"{detail2} (also failed on retry{fresh}; first try: {detail})", flaky=ok2)

    async def vitals(self, page):
        """A short health line for when nothing grew: is the page still animating?"""
        v = await page.evaluate("""() => new Promise(done => { let n = 0; const t0 = performance.now();
            (function f() { n++; if (performance.now() - t0 < 500) requestAnimationFrame(f); else {
                const c = document.getElementById('c');
                done({ fps: Math.round(n * 2), w: c ? c.width : 0, h: c ? c.height : 0,
                       vis: document.visibilityState, errs: (window.__errors || []).length }); } })(); })""")
        return f"page: {v['fps']} frames/s, canvas {v['w']}x{v['h']}, {v['vis']}, {v['errs']} errors"

    # --------------------------------------------------- G: grow & interact

    async def g1_grow(self):
        page = await self.open(self.vine_plain.replace("vine-plain", "vine-plain"))
        await self.grow(page)
        n, ms = await self.wait_count(page, "green", lambda v: v > 500, 10000)
        await page.context.close()
        return n > 500, f"{n} green px after {ms} ms of waiting"

    async def g2_bloom(self):
        page = await self.open(self.vine_plain)
        await self.grow(page)
        w, h = await self.size(page)
        hold = (await self.sweep_path(page))[-1]
        for _ in range(40):  # rest the pointer (touch held still) near the tip
            await self.point(page, *hold)
            await page.wait_for_timeout(50)
        n, ms = await self.wait_count(page, "petal", lambda v: v > 40, 6000)
        await page.context.close()
        return n > 40, f"{n} petal px: the tip bloomed while resting"

    async def g3_release(self):
        page = await self.open(self.vine_plain)
        await self.grow(page)
        await self.wait_count(page, "green", lambda v: v > 500, 10000)
        await self.release(page)
        gone, ms = await self.wait_count(page, "green", lambda v: v < 50, 8000)
        await page.context.close()
        page = await self.open(self.vine_links)
        await self.grow(page)
        await self.wait_count(page, "green", lambda v: v > 500, 10000)
        await self.release(page)
        await page.wait_for_timeout(2500)
        kept = await page.evaluate(COUNT, "green")
        await page.context.close()
        return gone < 50 and kept > 300, f"no links: withered to {gone} px in {ms} ms; with links (persist): kept {kept} px"

    async def g4_bury(self):
        page = await self.open(self.vine_links)
        await self.grow(page)
        await self.wait_count(page, "green", lambda v: v > 500, 10000)
        sx, gy = await self.ground(page)
        path = [(sx + (k % 2) * 3, gy - 2) for k in range(30)]
        await self.gesture(page, path, delay=40)
        gone, ms = await self.wait_count(page, "green", lambda v: v < 50, 8000)
        await page.context.close()
        return gone < 50, f"returned to the seed: {gone} green px after {ms} ms (persist does not prevent burying)"

    async def g5_birch(self):
        page = await self.open(self.birch_links)
        await self.grow(page, n=200, swings=17.0, reach=0.33)
        traces, ms = await self.wait_count(page, "trace", lambda v: v > 300, 10000)
        leaves = await page.evaluate(COUNT, "green")
        await page.context.close()
        return traces > 300 and leaves > 500, f"circuit birch: {traces} trace px, {leaves} green px"

    # ---------------------------------------------------------------- L: links

    async def l1_visible(self):
        page = await self.open(self.vine_links)
        await self.grow(page)
        waited = 0
        links = []
        while waited <= 8000 and not links:
            links = await page.evaluate(VISIBLE_LINKS)
            await page.wait_for_timeout(250)
            waited += 250
        detail = f"{len(links)} linked leaves visible"
        ok = bool(links)
        if ok and not self.mobile:
            a = page.locator(".leaf-link:not([hidden])").first
            box = await a.bounding_box()
            await page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2, steps=3)
            await page.wait_for_timeout(400)
            op = await a.evaluate("a => getComputedStyle(a.querySelector('span')).opacity")
            ok = float(op) > 0.5
            detail += f"; hover label opacity {op}"
        await page.context.close()
        return ok, detail

    async def follow_link(self, url):
        page = await self.open(url)
        await self.grow(page, n=200, swings=7.0)
        await page.locator(".leaf-link:not([hidden])").first.wait_for(state="visible", timeout=8000)
        # Linked leaves can sit close enough for their click areas to overlap;
        # a visitor reaches whichever link is on top. Aim at a link that is
        # unobstructed at its centre, and expect the link actually there.
        target = await page.evaluate(AIM)
        href, cx, cy = target["href"], target["x"], target["y"]
        if not self.mobile:
            # Like a visitor: move onto the leaf, let the plant settle (it holds
            # still while the pointer is on a link), then click the link that
            # is actually under the pointer. Branches can still shift while the
            # pointer travels there, so re-aim if it landed off every link.
            for _ in range(3):
                await page.mouse.move(cx, cy, steps=3)
                await page.wait_for_timeout(400)
                under = await page.evaluate(UNDER, [cx, cy])
                if under:
                    href = under
                    break
                t = await page.evaluate(AIM)
                href, cx, cy = t["href"], t["x"], t["y"]
        preview = ""
        if self.mobile:
            # A touch screen can't hover, so the first tap only shows where the
            # leaf goes; the second tap on the same leaf follows the link.
            start = page.url
            await page.touchscreen.tap(cx, cy)
            await page.wait_for_timeout(400)
            shown = await page.evaluate("""([x, y]) => { const e = document.elementFromPoint(x, y);
                const a = e && e.closest('a.leaf-link'); const s = a && a.querySelector('span');
                return s ? Number(getComputedStyle(s).opacity) : 0 }""", [cx, cy])
            if page.url != start or shown < 0.5:
                await page.context.close()
                return False, f"first tap should show the label and stay (label opacity {shown}, url {page.url})"
            preview = "label on first tap, "
        async with page.expect_navigation(timeout=8000):
            if self.mobile:
                await page.touchscreen.tap(cx, cy)
            else:
                await page.mouse.click(cx, cy)
        title = await page.title()
        ok = page.url == href and title.startswith("Target")
        await page.context.close()
        note = " (all linked leaves overlapped; followed the one on top)" if target["covered"] else ""
        return ok, (f"{preview}{'tapped' if self.mobile else 'clicked'} a leaf -> "
                    f"{page.url.rsplit('/', 1)[-1]} ({title!r}){note}")

    async def l2_follow(self):
        return await self.follow_link(self.vine_links)

    async def l2b_follow_birch(self):
        return await self.follow_link(self.birch_links)

    async def l3_keyboard(self):
        page = await self.open(self.vine_links)
        focused = """() => { const a = document.activeElement;
            if (!a || !a.closest('#link-list')) return null;
            const r = a.getBoundingClientRect(); return { label: a.textContent, w: r.width, h: r.height } }"""
        await page.keyboard.press("Tab")
        focus, how = await page.evaluate(focused), "Tab"
        if not focus:
            # Safari (WebKit) skips links on Tab by default; its users press
            # Option-Tab (Alt+Tab here), so the persona does too.
            await page.keyboard.press("Alt+Tab")
            focus, how = await page.evaluate(focused), "Option-Tab (Safari's link key)"
        if not focus or focus["w"] < 10:
            await page.context.close()
            return False, f"Tab did not reach a visible link: {focus}"
        async with page.expect_navigation(timeout=8000):
            await page.keyboard.press("Enter")
        ok = (await page.title()).startswith("Target")
        url = page.url.rsplit("/", 1)[-1]
        await page.context.close()
        return ok, f"{how} -> {focus['label']!r} (visible), Enter -> {url}"

    async def l4_names(self):
        page = await self.open(self.vine_links)
        names = [await page.get_by_role("link", name=f"Page {k}", exact=True).count() for k in range(1, 7)]
        nav = await page.get_by_role("navigation", name="Links").count()
        await page.context.close()
        return all(n == 1 for n in names) and nav == 1, f"links named Page 1..6: {names}; navigation landmark: {nav}"

    async def l5_unsafe(self):
        page = await self.open(self.hostile)
        hrefs = await page.evaluate("() => [...document.querySelectorAll('a')].map(a => a.getAttribute('href'))")
        labels = await page.evaluate("() => [...document.querySelectorAll('#link-list a')].map(a => a.textContent)")
        await page.context.close()
        bad = [h for h in hrefs if re.match(r"\s*(javascript|data|vbscript):", h or "", re.I) or "etc/passwd" in (h or "")]
        return not bad and sorted(labels) == ["mail", "ok", "relative"], f"kept {labels}; unsafe in page: {bad}"

    # ------------------------------------------------------ Y: layout & devices

    async def y1_fit(self):
        out = []
        sizes = [(320, 568), (390, 844), (1024, 768)] if self.mobile else [(800, 600), (1280, 800), (1920, 1080)]
        ok = True
        for w, h in sizes:
            page = await self.open(self.vine_plain, viewport={"width": w, "height": h})
            m = await page.evaluate("""() => ({ sw: document.documentElement.scrollWidth, sh: document.documentElement.scrollHeight,
                iw: innerWidth, ih: innerHeight, hint: document.getElementById('hint').getBoundingClientRect().right })""")
            _, g = await self.ground(page)
            fits = m["sw"] <= m["iw"] and m["sh"] <= m["ih"] and 0 < g < h and m["hint"] <= m["iw"] + 1
            ok &= fits
            out.append(f"{w}x{h}:{'ok' if fits else 'OVERFLOW'}")
            await page.context.close()
        return ok, "no scrollbars, crust and hint on screen at " + ", ".join(out)

    async def y2_rotate(self):
        vp = self.ctx_args.get("viewport") or {"width": 1280, "height": 800}
        page = await self.open(self.vine_plain)
        await self.grow(page)
        await self.wait_count(page, "green", lambda v: v > 500, 10000)
        await page.set_viewport_size({"width": vp["height"], "height": vp["width"]})  # rotate / resize
        await page.wait_for_timeout(300)
        w, h = await self.size(page)
        cw = await page.evaluate("() => document.getElementById('c').getBoundingClientRect().width")
        await self.grow(page)
        n, _ = await self.wait_count(page, "green", lambda v: v > 300, 10000)
        health = await self.health(page)
        await page.context.close()
        what = "rotated" if self.mobile else "resized"
        return n > 300 and abs(cw - w) < 1 and not health[0], f"{what} to {w}x{h}: canvas fills it, grows again ({n} px)"

    async def y3_density(self):
        out, ok = [], True
        for dpr in (1, 2, 3):
            page = await self.open(self.vine_plain, device_scale_factor=dpr)
            m = await page.evaluate("() => { const c = document.getElementById('c'); return [c.width, innerWidth, devicePixelRatio] }")
            want = round(m[1] * min(m[2], 2))
            good = abs(m[0] - want) <= 1
            ok &= good
            out.append(f"x{dpr}: {m[0]}px{'' if good else ' (want ' + str(want) + ')'}")
            await page.context.close()
        return ok, "canvas resolution follows the screen (capped at 2x): " + ", ".join(out)

    # ------------------------------------------------- S: speed & reliability

    async def s1_load(self):
        page = await self.open(self.vine_links)
        ms = page.load_ms
        await page.context.close()
        return ms < 5000, f"ready in {ms} ms (limit 5000)"

    async def s2_fps(self):
        page = await self.open(self.birch_links)
        path = await self.sweep_path(page, n=160, swings=13.0, reach=0.33)
        fps_task = asyncio.ensure_future(page.evaluate("""() => new Promise(done => { let n = 0; const t0 = performance.now();
            (function f() { n++; if (performance.now() - t0 < 3000) requestAnimationFrame(f);
                            else done(n / ((performance.now() - t0) / 1000)); })(); })"""))
        await self.gesture(page, path, delay=18)
        fps = round(await fps_task, 1)
        await page.context.close()
        return fps >= 15, f"{fps} frames/s while growing the circuit birch (limit 15; headless CI)"

    async def s3_clean(self):
        page = await self.open(self.birch_links)
        await self.grow(page)
        await self.release(page)
        await page.wait_for_timeout(500)
        errors, csp = await self.health(page)
        reqs = page.requests
        await page.context.close()
        return not errors and not csp and not reqs, f"errors: {errors[:2]}; policy violations: {csp[:2]}; network: {reqs[:2]}"

    async def s4_offline(self):
        page = await self.open(self.vine_links, offline=True)
        await self.grow(page)
        n, _ = await self.wait_count(page, "green", lambda v: v > 500, 10000)
        why = "" if n > 500 else "; " + await self.vitals(page)
        await page.context.close()
        return n > 500, f"works with the network switched off ({n} green px{why})"

    async def s5_stamina(self):
        page = await self.open(self.birch_links)
        for lap in range(4):  # ~12 s of continuous use: grow, wander, release, regrow
            await self.grow(page, n=120, swings=9.0 + lap)
            await self.release(page)
            await page.wait_for_timeout(300)
        errors, csp = await self.health(page)
        n = await page.evaluate(COUNT, "green")
        why = "" if n > 300 else "; " + await self.vitals(page)
        await page.context.close()
        return not errors and not csp and n > 300, f"4 laps of grow/release: {n} green px, errors {errors[:1]}{why}"

    # ---------------------------------------------------------------- run

    async def run(self):
        cases = [
            ("G1", "Grow by " + ("dragging a finger" if self.mobile else "moving the mouse"), self.g1_grow),
            ("G2", "Rest and the tip blooms", self.g2_bloom),
            ("G3", "Let go: withers (no links) / stays (links)", self.g3_release),
            ("G4", "Back to the seed buries the plant", self.g4_bury),
            ("G5", "Circuit birch grows traces and leaves", self.g5_birch),
            ("L1", "Linked leaves appear" + ("" if self.mobile else " with hover labels"), self.l1_visible),
            ("L2", ("Tap" if self.mobile else "Click") + " a vine leaf link -> right page", self.l2_follow),
            ("L2b", ("Tap" if self.mobile else "Click") + " a birch leaf link -> right page", self.l2b_follow_birch),
            ("L4", "Links have accessible names and a landmark", self.l4_names),
            ("L5", "Unsafe link addresses rejected", self.l5_unsafe),
            ("Y1", "Fits small and large screens", self.y1_fit),
            ("Y2", "Rotate" if self.mobile else "Resize the window", self.y2_rotate),
            ("Y3", "Sharp on high-density screens", self.y3_density),
            ("S1", "Loads quickly", self.s1_load),
            ("S2", "Smooth frame rate", self.s2_fps),
            ("S3", "No errors, policy violations or network use", self.s3_clean),
            ("S4", "Works offline", self.s4_offline),
            ("S5", "Stamina: repeated use stays clean", self.s5_stamina),
        ]
        if not self.mobile:
            cases.insert(8, ("L3", "Keyboard: Tab to the links, Enter to follow", self.l3_keyboard))
        for uid, name, fn in cases:
            await self.case(uid, name, fn)


async def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--persona", choices=["desktop", "mobile"], required=True)
    ap.add_argument("--browser", choices=["chromium", "firefox", "webkit"], default=None)
    ap.add_argument("--channel", default=None, help="branded build: chrome, msedge (Chromium only)")
    ap.add_argument("--device", default=None, help='mobile: a Playwright device, e.g. "iPhone 15", "Pixel 7"')
    ap.add_argument("--out", default=None, help="write results as JSON here")
    a = ap.parse_args()

    for page in (VINE, BIRCH):
        if not page.exists():
            sys.exit(f"missing {page.relative_to(ROOT)}: run `python3 build.py` first")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="seedling-e2e-"))
    async with async_playwright() as p:
        if a.persona == "mobile":
            dev = dict(p.devices[a.device or "Pixel 7"])
            engine = a.browser or dev.pop("default_browser_type")
            dev.pop("default_browser_type", None)
            ctx_args, label = dev, f"{a.device or 'Pixel 7'} ({engine})"
        else:
            engine = a.browser or "chromium"
            ctx_args = {"viewport": {"width": 1280, "height": 800}}
            label = {"chrome": "Google Chrome", "msedge": "Microsoft Edge"}.get(a.channel, engine.capitalize())
        launch = lambda: getattr(p, engine).launch(**({"channel": a.channel} if a.channel else {}))
        browser = await launch()
        version = browser.version
        persona = Persona(browser, a.persona, ctx_args, tmp)
        persona.relaunch = launch
        t0 = time.perf_counter()
        await persona.run()
        await persona.browser.close()

    passed = sum(r["pass"] for r in persona.results)
    report = {
        "persona": a.persona, "target": label, "engine": engine, "browser_version": version,
        "os": f"{platform.system()} {platform.release()}", "passed": passed, "total": len(persona.results),
        "seconds": round(time.perf_counter() - t0, 1), "results": persona.results,
    }
    print(f"\n{a.persona} persona on {label} {version} ({report['os']}): {passed}/{len(persona.results)} pass "
          f"in {report['seconds']} s")
    for r in persona.results:
        print(f"  {('FLAKY' if r.get('flaky') else 'PASS') if r['pass'] else 'FAIL'}  {r['id']:<4} {r['use_case']:<48} {r['detail']}")
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
    sys.exit(0 if passed == len(persona.results) else 1)


if __name__ == "__main__":
    asyncio.run(main())
