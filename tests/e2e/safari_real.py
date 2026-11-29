"""The desktop persona in *real* Safari (macOS only).

Playwright's WebKit is Safari's engine, but Safari itself adds its own
behaviour on top. This drives the actual Safari app through Apple's
`safaridriver` (W3C WebDriver), with a real pointer, on a GitHub macOS machine.

One-time setup on the Mac (CI does this):  sudo safaridriver --enable
Usage:  python3 tests/e2e/safari_real.py [--out results.json]

Note: Safari's Tab key skips links unless "Press Tab to highlight each item" is
turned on (Option-Tab otherwise), so keyboard navigation is covered by the
Playwright WebKit runs, not here.
"""
import argparse, functools, http.server, json, math, pathlib, platform, re, sys, tempfile, threading, time

from selenium import webdriver
from selenium.webdriver.common.actions import interaction
from selenium.webdriver.common.actions.action_builder import ActionBuilder
from selenium.webdriver.common.actions.pointer_input import PointerInput
from selenium.webdriver.common.by import By

ROOT = pathlib.Path(__file__).resolve().parents[2]
SETTINGS_RE = re.compile(r'(<script type="application/json" id="seedling-config">)(.*?)(</script>)', re.S)
COUNT = """const kind = arguments[0];
  const c = document.getElementById('c'), d = c.getContext('2d').getImageData(0, 0, c.width, c.height).data;
  let n = 0;
  for (let i = 0; i < d.length; i += 4) {
    const r = d[i], g = d[i + 1], b = d[i + 2];
    if (kind === 'green' && g > r + 15 && g > b) n++;
    else if (kind === 'trace' && g > r + 30 && g > b + 8 && g < 140) n++;
  }
  return n;"""
WATCH = """window.__errors = window.__errors || []; window.__csp = window.__csp || [];
  if (!window.__watching) { window.__watching = true;
    window.addEventListener('error', e => window.__errors.push(String(e.message)));
    document.addEventListener('securitypolicyviolation', e => window.__csp.push(e.violatedDirective)); }"""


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
        return self.d.execute_script(COUNT, kind)

    def case(self, uid, name, fn):
        try:
            ok, detail = fn()
        except Exception as e:
            ok, detail = False, f"{type(e).__name__}: {str(e).splitlines()[0][:200]}"
        self.results.append({"id": uid, "use_case": name, "pass": bool(ok), "detail": detail})

    # ---- use cases ----
    def load(self):
        ms = self.open("vine-links.html")
        return ms < 8000, f"ready in {ms} ms"

    def grow(self):
        self.open("vine-plain.html")
        self.sweep()
        n = self.wait(lambda: (lambda v: v if v > 500 else 0)(self.count("green")), 10) or self.count("green")
        return n > 500, f"{n} green px from real pointer moves"

    def wither(self):
        self.open("vine-plain.html")
        self.sweep()
        self.wait(lambda: self.count("green") > 500, 10)
        self.d.execute_script("document.documentElement.dispatchEvent(new PointerEvent('pointerleave'))")
        ok = self.wait(lambda: self.count("green") < 50, 8)
        return bool(ok), f"pointer left: {self.count('green')} green px remain"

    def follow(self, page):
        self.open(page)
        self.sweep(n=160, swings=7.0)
        links = self.wait(lambda: [a for a in self.d.find_elements(By.CSS_SELECTOR, ".leaf-link") if a.is_displayed()], 8)
        if not links:
            return False, "no linked leaf appeared"
        href = links[0].get_attribute("href")
        links[0].click()
        ok = self.wait(lambda: self.d.current_url == href, 8)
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
        t = self.wait(lambda: (lambda v: v if v > 300 else 0)(self.count("trace")), 10) or self.count("trace")
        return t > 300, f"circuit birch: {t} trace px"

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
        print(f"  {'PASS' if r['pass'] else 'FAIL'}  {r['id']:<4} {r['use_case']:<44} {r['detail']}")
    if a.out:
        pathlib.Path(a.out).write_text(json.dumps(report, indent=2), encoding="utf-8")
    sys.exit(0 if passed == len(persona.results) else 1)


if __name__ == "__main__":
    main()
