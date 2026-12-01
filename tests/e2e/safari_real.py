"""The desktop persona in *real* Safari (macOS only).

Playwright's WebKit is Safari's engine, but Safari itself adds its own
behaviour on top. This drives the actual Safari app through Apple's
`safaridriver` (W3C WebDriver), with a real pointer, on a GitHub macOS machine.

One-time setup on the Mac (CI does this):  sudo safaridriver --enable
Usage:  python3 tests/e2e/safari_real.py [--out results.json]

Keyboard navigation is covered by the Playwright WebKit runs, not here.

Safari's WebDriver screenshots can leave out what a page draws on a canvas, and
Safari refuses canvas readback. So growth is checked from the screenshot first
and, if that shows nothing, from the drawing itself: a small probe counts the
strong green strokes and fills the page asks Safari to paint each frame.
"""
import argparse, functools, http.server, json, math, pathlib, platform, re, struct, sys, tempfile, threading, time, zlib

from selenium import webdriver
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.common.by import By

ROOT = pathlib.Path(__file__).resolve().parents[2]
SETTINGS_RE = re.compile(r'(<script type="application/json" id="seedling-config">)(.*?)(</script>)', re.S)
# Safari refuses to let scripts read canvas pixels back (getImageData throws
# "The object is in an invalid state", likely its anti-fingerprinting
# protection), so pixels are counted from real screenshots: what the visitor sees.


def png_pixels(data: bytes):
    """Decode an 8-bit RGB/RGBA PNG (what WebDriver screenshots are) with the
    standard library. Yields (r, g, b) for every pixel."""
    assert data[:8] == b"\x89PNG\r\n\x1a\n", "not a PNG"
    pos, idat, w = 8, b"", 0
    while pos < len(data):
        n, kind = struct.unpack(">I4s", data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + n]
        if kind == b"IHDR":
            w, h, depth, ctype = struct.unpack(">IIBB", body[:10])
            assert depth == 8 and ctype in (2, 6), f"unsupported PNG (depth {depth}, type {ctype})"
            bpp = 4 if ctype == 6 else 3
        elif kind == b"IDAT":
            idat += body
        pos += 12 + n
    raw, stride, prev = zlib.decompress(idat), w * bpp, bytearray(w * bpp)
    for y in range(h):
        f, line = raw[y * (stride + 1)], bytearray(raw[y * (stride + 1) + 1:(y + 1) * (stride + 1)])
        for i in range(stride):
            a = line[i - bpp] if i >= bpp else 0
            b, c = prev[i], prev[i - bpp] if i >= bpp else 0
            if f == 1: line[i] = (line[i] + a) & 255
            elif f == 2: line[i] = (line[i] + b) & 255
            elif f == 3: line[i] = (line[i] + ((a + b) >> 1)) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[i] = (line[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        for x in range(0, stride, bpp):
            yield line[x], line[x + 1], line[x + 2]
        prev = line
WATCH = """window.__errors = window.__errors || []; window.__csp = window.__csp || [];
  if (!window.__watching) { window.__watching = true;
    window.addEventListener('error', e => window.__errors.push(String(e.message)));
    document.addEventListener('securitypolicyviolation', e => window.__csp.push(e.violatedDirective)); }"""


# Counts strong (alpha > 0.3) green strokes and fills, and animation frames.
PROBE = """if (!window.__probe) {
  window.__probe = { green: 0, frames: 0 };
  const P = CanvasRenderingContext2D.prototype;
  const strong = s => { const m = String(s).match(/^#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})$/i);
    let r, g, b, a = 1;
    if (m) { r = parseInt(m[1], 16); g = parseInt(m[2], 16); b = parseInt(m[3], 16); }
    else { const n = String(s).match(/[\\d.]+/g); if (!n || n.length < 3) return false;
           [r, g, b] = n.map(Number); if (n.length > 3) a = Number(n[3]); }
    return a > 0.3 && g > r + 15 && g > b; };
  for (const [fn, prop] of [['stroke', 'strokeStyle'], ['fill', 'fillStyle']]) {
    const orig = P[fn];
    P[fn] = function (...args) { if (strong(this[prop])) window.__probe.green++; return orig.apply(this, args); };
  }
  const tick = () => { window.__probe.frames++; requestAnimationFrame(tick); }; requestAnimationFrame(tick);
}"""
SAMPLE = """const done = arguments[arguments.length - 1];
  window.__probe.green = 0; window.__probe.frames = 0;
  setTimeout(() => done([window.__probe.green, window.__probe.frames]), 500);"""
GROWN, GONE = 5.0, 0.5  # green draws per frame (Chromium: ~56-74 grown, 0 bare seed)


def write_variant(src: pathlib.Path, block: str, out: pathlib.Path):
    html = src.read_text(encoding="utf-8")
    out.write_text(SETTINGS_RE.sub(lambda m: m.group(1) + block + m.group(3), html, count=1), encoding="utf-8")


class SafariPersona:
    def __init__(self, base, driver):
        self.base, self.d, self.results = base, driver, []

    def open(self, name):
        t0 = time.perf_counter()
        self.d.get(f"{self.base}/{name}")
        self.wait(lambda: self.d.execute_script("const c = document.getElementById('c'); return !!c && c.width > 0"), 10)
        self.d.execute_script(WATCH)
        self.d.execute_script(PROBE)
        time.sleep(0.3)
        return round((time.perf_counter() - t0) * 1000)

    def wait(self, cond, seconds):
        end = time.time() + seconds
        while True:
            v = cond()
            if v or time.time() > end:
                return v
            time.sleep(0.25)

    def size(self):
        return self.d.execute_script("return [innerWidth, innerHeight]")

    def sweep(self, n=120, swings=5.0, reach=0.3):
        """A real pointer moving in an upward S-curve, via W3C actions."""
        w, h = self.size()
        g = min(h * 0.8, h - 60)
        top = max(h * 0.12, 30)
        ab = ActionBuilder(self.d, mouse=PointerInput(interaction.POINTER_MOUSE, "mouse"), duration=25)
        for k in range(n):
            x = w / 2 + w * reach * math.sin(k / n * swings)
            y = g - 25 - (g - 25 - top) * k / n
            ab.pointer_action.move_to_location(int(x), int(y))
        ab.perform()

    def count(self, kind):
        n = 0
        for r, g, b in png_pixels(self.d.get_screenshot_as_png()):
            if kind == "green" and g > r + 15 and g > b:
                n += 1
            elif kind == "trace" and g > r + 30 and g > b + 8 and g < 140:
                n += 1
        return n

    def drawn(self):
        """Strong green draws per animation frame over half a second."""
        g, f = self.d.execute_async_script(SAMPLE)
        return g / max(f, 1)

    def evidence(self, kind, need):
        """(ok, detail): screenshot pixels if the screenshot shows the plant,
        otherwise what Safari was asked to draw."""
        px = self.wait(lambda: (lambda v: v if v > need else 0)(self.count(kind)), 6) or self.count(kind)
        if px > need:
            return True, f"{px} {kind} px in the screenshot"
        per = self.wait(lambda: (lambda v: v if v >= GROWN else 0)(self.drawn()), 6) or self.drawn()
        return per >= GROWN, (f"{per:.1f} green draws per frame (limit {GROWN}); "
                              f"Safari's screenshot showed {px} {kind} px (it can omit canvas content)")

    @staticmethod
    def attempt(fn):
        try:
            return fn()
        except Exception as e:
            return False, f"{type(e).__name__}: {str(e).splitlines()[0][:200]}"

    def case(self, uid, name, fn):
        # One retry for CI hiccups; a pass on the retry is marked flaky.
        ok, detail = self.attempt(fn)
        flaky = False
        if not ok:
            ok2, detail2 = self.attempt(fn)
            ok, flaky = ok2, ok2
            detail = f"{detail2} (first try failed: {detail})" if ok2 else detail2
        self.results.append({"id": uid, "use_case": name, "pass": bool(ok), "detail": detail, "flaky": flaky})

    # ---- use cases ----
    def load(self):
        ms = self.open("vine-links.html")
        return ms < 8000, f"ready in {ms} ms"

    def grow(self):
        self.open("vine-plain.html")
        self.sweep()
        ok, detail = self.evidence("green", 500)
        return ok, f"real pointer moves: {detail}"

    def wither(self):
        self.open("vine-plain.html")
        self.sweep()
        grown = self.wait(lambda: (lambda v: v if v >= GROWN else 0)(self.drawn()), 8) or self.drawn()
        if grown < GROWN:
            return False, f"never grew: {grown:.1f} green draws per frame"
        self.d.execute_script("document.documentElement.dispatchEvent(new PointerEvent('pointerleave'))")
        self.wait(lambda: self.drawn() < GONE, 8)
        left = self.drawn()
        return left < GONE, f"grown {grown:.1f} -> {left:.1f} green draws per frame after the pointer left"

    def follow(self, page):
        self.open(page)
        self.sweep(n=160, swings=7.0)
        links = self.wait(lambda: [a for a in self.d.find_elements(By.CSS_SELECTOR, ".leaf-link") if a.is_displayed()], 8)
        if not links:
            return False, "no linked leaf appeared"
        # Linked leaves' click areas can overlap; aim at an unobstructed one and
        # expect whichever link is actually on top there.
        aim = """const vis = [...document.querySelectorAll('.leaf-link')].filter(a => !a.hidden);
            const at = a => { const r = a.getBoundingClientRect(); const x = r.left + r.width / 2, y = r.top + r.height / 2;
                              const top = document.elementFromPoint(x, y); return { x, y, top: top && top.closest('a') }; };
            for (const a of vis) { const p = at(a); if (p.top === a) return { x: p.x, y: p.y, href: a.href }; }
            const p = at(vis[0]); return { x: p.x, y: p.y, href: p.top ? p.top.href : vis[0].href };"""
        under = """const e = document.elementFromPoint(arguments[0], arguments[1]); const a = e && e.closest('a.leaf-link');
            return a ? a.href : null;"""
        # Like a visitor: move onto the leaf, let the plant settle (it holds
        # still while the pointer is on a link), then click the link actually
        # under the pointer; re-aim if branches shifted it away on the way.
        t = self.d.execute_script(aim)
        x, y, href = int(t["x"]), int(t["y"]), t["href"]
        for _ in range(3):
            ab = ActionBuilder(self.d, mouse=PointerInput(interaction.POINTER_MOUSE, "mouse"), duration=60)
            ab.pointer_action.move_to_location(x, y)
            ab.perform()
            time.sleep(0.4)
            h = self.d.execute_script(under, x, y)
            if h:
                href = h
                break
            t = self.d.execute_script(aim)
            x, y, href = int(t["x"]), int(t["y"]), t["href"]
        ab = ActionBuilder(self.d, mouse=PointerInput(interaction.POINTER_MOUSE, "mouse"), duration=60)
        ab.pointer_action.click()
        ab.perform()
        # The address changes before the new page has loaded: wait for both.
        ok = self.wait(lambda: self.d.current_url == href and self.d.title.startswith("Target"), 8)
        title = self.d.title
        return bool(ok) and title.startswith("Target"), f"clicked a leaf -> {self.d.current_url.rsplit('/', 1)[-1]} ({title!r})"

    def unsafe(self):
        self.open("hostile.html")
        labels = self.d.execute_script("return [...document.querySelectorAll('#link-list a')].map(a => a.textContent)")
        hrefs = self.d.execute_script("return [...document.querySelectorAll('a')].map(a => a.getAttribute('href'))")
        bad = [h for h in hrefs if re.match(r"\s*(javascript|data|vbscript):", h or "", re.I) or "etc/passwd" in (h or "")]
        return not bad and sorted(labels) == ["mail", "ok", "relative"], f"kept {labels}; unsafe: {bad}"

    def birch(self):
        self.open("birch-links.html")
        self.sweep(n=200, swings=17.0, reach=0.33)
        ok, detail = self.evidence("trace", 300)
        return ok, f"circuit birch: {detail}"

    def clean(self):
        self.open("birch-links.html")
        self.sweep()
        errors, csp = self.d.execute_script("return [window.__errors, window.__csp]")
        return not errors and not csp, f"errors: {errors[:2]}; policy violations: {csp[:2]}"

    def run(self):
        self.case("S1", "Loads quickly", self.load)
        self.case("G1", "Grow by moving the mouse", self.grow)
        self.case("G3", "Let go: withers (no links)", self.wither)
        self.case("G5", "Circuit birch grows traces and leaves", self.birch)
        self.case("L2", "Click a vine leaf link -> right page", lambda: self.follow("vine-links.html"))
        self.case("L2b", "Click a birch leaf link -> right page", lambda: self.follow("birch-links.html"))
        self.case("L5", "Unsafe link addresses rejected", self.unsafe)
        self.case("S3", "No errors or policy violations", self.clean)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out")
    a = ap.parse_args()
    site = pathlib.Path(tempfile.mkdtemp(prefix="seedling-safari-"))
    for k in range(1, 7):
        (site / f"target-{k}.html").write_text(f"<!doctype html><meta charset=utf-8><title>Target {k}</title>", encoding="utf-8")
    links = ", ".join(f'{{ "href": "target-{k}.html", "label": "Page {k}" }}' for k in range(1, 7))
    write_variant(ROOT / "seedling.html", f'{{ "links": [ {links} ], "persist": true }}', site / "vine-links.html")
    write_variant(ROOT / "seedling.html", '{ "links": [] }', site / "vine-plain.html")
    write_variant(ROOT / "demos" / "circuit-birch.html", f'{{ "style": "circuit-birch", "links": [ {links} ], "persist": true }}',
                  site / "birch-links.html")
    write_variant(ROOT / "seedling.html", """{ "links": [
      { "href": "javascript:alert(1)", "label": "a" }, { "href": " JaVaScRiPt:alert(2)", "label": "b" },
      { "href": "java\\tscript:alert(3)", "label": "c" }, { "href": "data:text/html,x", "label": "d" },
      { "href": "vbscript:x", "label": "e" }, { "href": "file:///etc/passwd", "label": "f" },
      { "href": "\\u0001javascript:alert(7)", "label": "g" }, { "href": "https://example.com/ok", "label": "ok" },
      { "href": "target-1.html", "label": "relative" }, { "href": "mailto:a@example.com", "label": "mail" } ] }""",
                  site / "hostile.html")

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(site))
    handler.log_message = lambda *args: None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()

    driver = webdriver.Safari()
    driver.set_window_size(1280, 900)
    t0 = time.perf_counter()
    try:
        persona = SafariPersona(f"http://127.0.0.1:{server.server_port}", driver)
        version = driver.capabilities.get("browserVersion", "?")
        persona.run()
    finally:
        driver.quit()
        server.shutdown()
    passed = sum(r["pass"] for r in persona.results)
    report = {"persona": "desktop", "target": "Safari (real)", "engine": "safari", "browser_version": version,
              "os": f"macOS {platform.mac_ver()[0]}", "passed": passed, "total": len(persona.results),
              "seconds": round(time.perf_counter() - t0, 1), "results": persona.results}
    print(f"\ndesktop persona on Safari {version} (macOS {platform.mac_ver()[0]}): {passed}/{len(persona.results)} pass")
    for r in persona.results:
        print(f"  {('FLAKY' if r.get('flaky') else 'PASS') if r['pass'] else 'FAIL'}  {r['id']:<4} {r['use_case']:<44} {r['detail']}")
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
    sys.exit(0 if passed == len(persona.results) else 1)


if __name__ == "__main__":
    main()
