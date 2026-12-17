"""Smoke test for the select-and-enquire flow, phone and desktop.
Run:  python -m http.server 8765  then  python tests/test_smoke.py http://localhost:8765/
"""
import asyncio
import sys
from urllib.parse import unquote, urlparse, parse_qs
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765/"
SIZES = {"phone": (390, 844), "desktop": (1280, 800)}
results = []

TICK_GEOMETRY = """tr => {
  const box = tr.querySelector('.box').getBoundingClientRect();
  const s = getComputedStyle(tr.querySelector('.box'), '::before');
  const cell = tr.querySelector('td.ck').getBoundingClientRect();
  return {boxX: box.left + box.width / 2, boxY: box.top + box.height / 2,
          tickW: parseFloat(s.width), tickH: parseFloat(s.height), tickBorder: s.borderBottomWidth,
          tickColor: s.borderBottomColor, transform: s.transform,
          cellW: cell.width, cellH: cell.height, rowH: tr.getBoundingClientRect().height,
          fill: getComputedStyle(tr.querySelector('.box')).backgroundColor};
}"""

TICK_CENTRE = """tr => {
  // render the tick alone and measure where its pixels sit inside the circle
  const box = tr.querySelector('.box');
  const r = box.getBoundingClientRect();
  return {left: r.left, top: r.top, w: r.width, h: r.height};
}"""


def check(name, ok, info=""):
    results.append((name, bool(ok), info))


async def tick_offset(pg, tr):
    """Distance in px between the centre of the tick's drawn pixels and the circle centre."""
    r = await tr.evaluate(TICK_CENTRE)
    shot = await pg.screenshot(clip={"x": r["left"], "y": r["top"], "width": r["w"], "height": r["h"]}, scale="css")
    from PIL import Image
    import io
    im = Image.open(io.BytesIO(shot)).convert("RGB")
    w, h = im.size
    cx, cy = w / 2, h / 2
    fill = im.getpixel((int(w * 0.18), int(cy)))  # circle colour left of the tick
    far = lambda c: sum(abs(a - b) for a, b in zip(c, fill)) > 180
    pts = [(x, y) for y in range(h) for x in range(w)
           if far(im.getpixel((x, y))) and (x - cx) ** 2 + (y - cy) ** 2 < (w / 2 - 3) ** 2]
    if not pts:
        return None
    mx = (min(p[0] for p in pts) + max(p[0] for p in pts)) / 2
    my = (min(p[1] for p in pts) + max(p[1] for p in pts)) / 2
    return round(((mx - cx) ** 2 + (my - cy) ** 2) ** 0.5, 2)


async def run(b, label, w, h):
    ctx = await b.new_context(viewport={"width": w, "height": h}, has_touch=w < 800)
    pg = await ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: errs.append(m.text) if m.type == "error" and "fonts.g" not in m.text else None)
    await pg.route("**/wa.me/**", lambda r: r.fulfill(status=204))

    await pg.goto(BASE)
    await pg.wait_for_selector("a.sc")
    check(f"{label}: home loads", await pg.locator("a.sc").count() == 4)

    for series in ["lite", "classic", "pro", "ultra"]:
        await pg.goto(BASE + "#" + series)
        await pg.wait_for_selector("tbody tr")
        tr = pg.locator("tbody tr").first
        await tr.scroll_into_view_if_needed()
        g = await tr.evaluate(TICK_GEOMETRY)
        check(f"{label} {series}: + target >= 44px", g["cellW"] >= 44 and g["rowH"] >= 44, g)
        await tr.click()
        await pg.wait_for_timeout(250)
        check(f"{label} {series}: tap ticks", await tr.evaluate("t => t.classList.contains('sel') && t.getAttribute('aria-checked') === 'true'"))
        off = await tick_offset(pg, tr)
        check(f"{label} {series}: tick centred (<= 2px)", off is not None and off <= 2, off)
        await tr.click()
        await pg.wait_for_timeout(250)
        check(f"{label} {series}: second tap unticks", await tr.evaluate("t => !t.classList.contains('sel')"))
        check(f"{label} {series}: count back to 0", (await pg.inner_text("#cnt")) == "0")

    # tick 3 rows across 2 series, then check the WhatsApp link
    picked = []
    await pg.goto(BASE + "#lite")
    await pg.wait_for_selector("tbody tr")
    for i in (0, 4):
        tr = pg.locator("tbody tr").nth(i)
        await tr.scroll_into_view_if_needed()
        await tr.click()
        picked.append(await tr.get_attribute("data-c"))
    await pg.goto(BASE + "#pro")
    await pg.wait_for_selector("tbody tr")
    tr = pg.locator("tbody tr").nth(2)
    await tr.scroll_into_view_if_needed()
    await tr.click()
    picked.append(await tr.get_attribute("data-c"))
    check(f"{label}: count shows 3", (await pg.inner_text("#cnt")) == "3")
    check(f"{label}: enquiry bar visible", await pg.locator("#dock button").is_visible())
    await pg.click("#dock button")
    await pg.wait_for_timeout(400)
    check(f"{label}: sheet lists 3", await pg.locator("#selList > div").count() == 3)
    async with pg.expect_request(lambda r: "wa.me" in r.url, timeout=5000) as req:
        await pg.click("button.skip")
    msg = unquote((await req.value).url.split("text=", 1)[1])
    listed = [line for line in msg.splitlines() if line.startswith("• ")]
    check(f"{label}: message lists exactly 3", len(listed) == 3 and all(any(f"({c})" in l for l in listed) for c in picked), listed)
    link = msg.split("My selection: ")[1].strip()
    codes = parse_qs(urlparse(link).query).get("e", [""])[0].split(",")
    check(f"{label}: selection link holds the 3 codes", sorted(codes) == sorted(picked), codes)
    check(f"{label}: no console errors", not errs, errs[:3])
    await ctx.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for label, (w, h) in SIZES.items():
            await run(b, label, w, h)
        await b.close()
    fails = [r for r in results if not r[1]]
    for name, ok, info in fails:
        print(f"FAIL  {name}  {info}")
    print(f"\n{len(results) - len(fails)}/{len(results)} passed")
    sys.exit(1 if fails else 0)

asyncio.run(main())
