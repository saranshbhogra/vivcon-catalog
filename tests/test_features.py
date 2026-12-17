"""Checks for search, language switch, quantity and business type, offline.
Run:  python -m http.server 8765  then  python tests/test_features.py http://localhost:8765/
"""
import asyncio
import sys
from urllib.parse import unquote, urlparse, parse_qs
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765/"
results = []


def check(name, ok, info=""):
    results.append((name, bool(ok), info))


async def wa_message(pg, action):
    sent = {}

    async def grab(route):
        sent["url"] = route.request.url
        await route.fulfill(status=204, body="")
    await pg.context.route("**/wa.me/**", grab)
    await pg.context.route("**/api.whatsapp.com/**", grab)
    await action()
    await pg.wait_for_timeout(800)
    url = sent.get("url", "")
    q = parse_qs(urlparse(url).query)
    return unquote(q.get("text", [""])[0])


async def run(b, w, h, label):
    ctx = await b.new_context(viewport={"width": w, "height": h}, has_touch=w < 800, service_workers="allow")
    pg = await ctx.new_page()
    errs = []
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.on("console", lambda m: m.type == "error" and errs.append(m.text))
    await pg.goto(BASE)
    await pg.wait_for_selector("#seriesGrid a")

    # global search
    await pg.fill("#q", "63A")
    await pg.wait_for_timeout(400)
    rows = await pg.locator("#results tbody tr:visible").count()
    check(f"{label}: search 63A finds rows", rows >= 4, rows)
    check(f"{label}: series grid hidden while searching", not await pg.locator("#pick").is_visible())
    allhave = await pg.evaluate("[...document.querySelectorAll('#results tbody tr')].every(r=>r.textContent.includes('63'))")
    check(f"{label}: every search row matches 63", allhave)
    await pg.fill("#q", "zzzz")
    await pg.wait_for_timeout(400)
    check(f"{label}: no-match text", "No products" in await pg.inner_text("#results"))
    await pg.fill("#q", "")
    await pg.wait_for_timeout(400)
    check(f"{label}: clearing search shows series", await pg.locator("#pick").is_visible())

    # select from search results, then in series page
    await pg.fill("#q", "isolator")
    await pg.wait_for_timeout(400)
    first = pg.locator("#results tbody tr").first
    await first.scroll_into_view_if_needed()
    await first.click()
    check(f"{label}: select from search", await pg.inner_text("#cnt") == "1")
    await pg.fill("#q", "")
    await pg.wait_for_timeout(300)

    await pg.goto(BASE + "#lite")
    await pg.wait_for_selector("#svBody tbody tr")
    await pg.fill("#q2", "DP")
    await pg.wait_for_timeout(400)
    vis = await pg.evaluate("[...document.querySelectorAll('#svBody tbody tr')].filter(r=>r.offsetParent).length")
    tot = await pg.locator("#svBody tbody tr").count()
    check(f"{label}: series filter narrows rows", 0 < vis < tot, f"{vis}/{tot}")
    await pg.fill("#q2", "")
    await pg.wait_for_timeout(400)
    vis2 = await pg.evaluate("[...document.querySelectorAll('#svBody tbody tr')].filter(r=>r.offsetParent).length")
    check(f"{label}: clearing filter shows all", vis2 == tot, f"{vis2}/{tot}")

    tr = pg.locator("#svBody tbody tr").nth(1)
    await tr.scroll_into_view_if_needed()
    await tr.click()
    check(f"{label}: two selected", await pg.inner_text("#cnt") == "2")

    # sheet: quantity + business type
    await pg.click(".enq-btn")
    await pg.wait_for_timeout(400)
    qs = pg.locator("#selList select.qty")
    check(f"{label}: quantity dropdown per item", await qs.count() == 2)
    await qs.nth(1).select_option("10")
    check(f"{label}: business type dropdown", await pg.locator("#btype option").count() == 8)
    await pg.select_option("#btype", "Distributor")
    await pg.fill("#fields input[data-f=Name]", "Ram")
    await pg.fill("#fields input[data-f=City]", "Pokhara")
    msg = await wa_message(pg, lambda: pg.click('button.btn.wa[onclick="send()"]'))
    check(f"{label}: message has quantity", "× 10 boxes" in msg, msg[:300])
    check(f"{label}: message has business type", "(Distributor)" in msg)
    link = next((l for l in msg.split() if "?e=" in l), "")
    lq = parse_qs(urlparse(link).query)
    check(f"{label}: link has q and t", lq.get("q") and lq.get("t") == ["Distributor"], link)

    # salesman view shows them
    await pg.goto(link.replace("https://saranshbhogra.github.io/vivcon-catalog/", BASE))
    await pg.wait_for_timeout(800)
    body = await pg.inner_text("body")
    check(f"{label}: enquiry view shows type", "Distributor" in body)
    check(f"{label}: enquiry view shows qty pill", await pg.locator(".qpill").count() >= 1)

    # language
    await pg.goto(BASE)
    await pg.wait_for_selector("#seriesGrid a")
    await pg.select_option("#lang", "ne")
    check(f"{label}: Nepali hero", "सुरक्षा" in await pg.inner_text(".whero"))
    await pg.goto(BASE + "#pro")
    await pg.wait_for_selector("#svBody tbody tr")
    check(f"{label}: Nepali category", "स्विच" in await pg.inner_text("#svBody") or "सुरक्षा" in await pg.inner_text("#svBody"))
    await pg.reload()
    await pg.wait_for_selector("#svBody tbody tr")
    check(f"{label}: language kept after reload", await pg.input_value("#lang") == "ne")
    await pg.select_option("#lang", "hi")
    check(f"{label}: Hindi title", "सीरीज़" in await pg.inner_text("#svTitle"))
    await pg.select_option("#lang", "en")
    check(f"{label}: back to English", "Series" in await pg.text_content("#svTitle"))

    # offline
    await pg.goto(BASE)
    await pg.wait_for_selector("#seriesGrid a")
    await pg.evaluate("navigator.serviceWorker.ready")
    await pg.wait_for_timeout(2500)
    await pg.reload()
    await pg.wait_for_selector("#seriesGrid a")
    await ctx.set_offline(True)
    await pg.goto(BASE + "#classic")
    ok = True
    try:
        await pg.wait_for_selector("#svBody tbody tr", timeout=5000)
    except Exception:
        ok = False
    check(f"{label}: works offline", ok)
    imgs = await pg.evaluate("Promise.all([...document.querySelectorAll('#svBody img')].slice(0,6).map(i=>i.decode().then(()=>i.naturalWidth>0).catch(()=>false)))")
    check(f"{label}: photos load offline", imgs and all(imgs), imgs)
    await ctx.set_offline(False)

    errs = [e for e in errs if "ERR_INTERNET_DISCONNECTED" not in e and "Failed to load resource" not in e]
    check(f"{label}: no console errors", not errs, errs[:3])
    await ctx.close()


async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await run(b, 390, 844, "phone")
        await run(b, 1280, 800, "desktop")
        await b.close()
    bad = [r for r in results if not r[1]]
    for n, ok, info in results:
        if not ok:
            print("FAIL", n, info)
    print(f"{len(results) - len(bad)}/{len(results)} passed")
    sys.exit(1 if bad else 0)


asyncio.run(main())
