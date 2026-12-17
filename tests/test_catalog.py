"""Front-end checks for the catalogue page.
Run:  python -m http.server 8765  (in the repo folder)  then  python tests/test_catalog.py
"""
import asyncio, json, sys
from urllib.parse import unquote, urlparse, parse_qs
from playwright.async_api import async_playwright

BASE = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8765/"
DEVICES = {"phone-320": (320, 640), "iphone-390": (390, 844), "android-412": (412, 915), "tablet-768": (768, 1024), "desktop-1440": (1440, 900)}
SERIES = ["lite", "classic", "pro", "ultra"]
results = []

def check(name, ok, info=""):
    results.append((name, bool(ok), info))

async def new_page(b, w, h, **kw):
    ctx = await b.new_context(viewport={"width": w, "height": h}, has_touch=w < 800, **kw)
    pg = await ctx.new_page()
    pg.errs = []
    pg.on("pageerror", lambda e: pg.errs.append(str(e)))
    pg.on("console", lambda m: pg.errs.append(m.text) if m.type == "error" and "fonts.g" not in m.text else None)
    pg.bad = []
    pg.on("response", lambda r: pg.bad.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    return ctx, pg

async def capture_wa(pg, action):
    """Run action, return the WhatsApp message text (navigation is intercepted)."""
    await pg.evaluate("""() => { window.__wa = null;
        const d = Object.getOwnPropertyDescriptor(Location.prototype, 'href'); }""")
    async with pg.expect_request(lambda r: "wa.me" in r.url, timeout=5000) as req:
        await action()
    url = (await req.value).url
    return url, unquote(url.split("text=", 1)[1])

async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch()
        await b.new_context()
        # 1. every device × every series: renders, no errors, no sideways scroll, photos load
        for dn, (w, h) in DEVICES.items():
            ctx, pg = await new_page(b, w, h)
            await pg.route("**/wa.me/**", lambda r: r.fulfill(status=204))
            await pg.goto(BASE); await pg.wait_for_selector("a.sc")
            check(f"{dn} home: 4 series cards", await pg.locator("a.sc").count() == 4)
            check(f"{dn} home: full PDF link", (await pg.get_attribute("#fullDl", "href") or "").endswith(".pdf"))
            ov = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
            check(f"{dn} home: no sideways scroll", ov <= 0, f"{ov}px")
            for s in SERIES:
                await pg.goto(BASE + "#" + s); await pg.wait_for_selector("tbody tr")
                await pg.evaluate("document.querySelectorAll('img').forEach(i=>i.loading='eager')")
                await pg.evaluate("window.scrollTo(0, document.body.scrollHeight)"); await pg.wait_for_timeout(500)
                broken = await pg.evaluate("Promise.all([...document.images].map(i=>i.decode().then(()=>0).catch(()=>i.src))).then(a=>a.filter(Boolean))")
                ov = await pg.evaluate("document.documentElement.scrollWidth - innerWidth")
                rows = await pg.locator("tbody tr").count()
                pdf = await pg.get_attribute("#svPdf", "href")
                check(f"{dn} {s}: rows", rows > 100, rows)
                check(f"{dn} {s}: photos load", not broken, broken[:2])
                check(f"{dn} {s}: no sideways scroll", ov <= 0, f"{ov}px")
                check(f"{dn} {s}: series PDF link", pdf and s in pdf.lower(), pdf)
            check(f"{dn}: no JS errors", not pg.errs, pg.errs[:3])
            check(f"{dn}: no failed requests", not [x for x in pg.bad if "fonts" not in x], pg.bad[:3])
            await ctx.close()

        # 2. enquiry flow on a phone
        ctx, pg = await new_page(b, 390, 844)
        await pg.route("**/wa.me/**", lambda r: r.fulfill(status=204))
        await pg.goto(BASE + "?src=NEP-DEC26"); await pg.wait_for_selector("a.sc")
        await pg.click("a.sc >> nth=0"); await pg.wait_for_selector("tbody tr")
        dock_hidden = await pg.evaluate("!document.getElementById('dock').classList.contains('show')")
        check("dock hidden with nothing selected", dock_hidden)
        rows = pg.locator("tbody tr")
        await rows.nth(0).click(); await rows.nth(1).click(); await rows.nth(1).click()
        check("tap twice unselects", (await pg.inner_text("#cnt")) == "1")
        await pg.goto(BASE + "#ultra"); await pg.wait_for_selector("tbody tr")
        await pg.locator("tbody tr").nth(5).click()
        check("selection kept across series", (await pg.inner_text("#cnt")) == "2")
        await pg.click("#dock button")
        check("form opens", await pg.evaluate("document.body.classList.contains('open')"))
        check("page behind locked", await pg.evaluate("getComputedStyle(document.body).overflow") == "hidden")
        await pg.click(".sheet .btn.wa")
        check("empty fields show a message", "fill" in (await pg.inner_text("#err")).lower())
        await pg.fill("input[data-f=Name]", "Rām & Sons #1 😀")
        await pg.fill("input[data-f=City]", "काठमाडौं")
        url, msg = await capture_wa(pg, lambda: pg.click(".sheet .btn.wa"))
        check("goes to the right WhatsApp number", "wa.me/919971714971" in url, url[:60])
        check("message has name + city (special characters)", "Rām & Sons #1 😀" in msg and "काठमाडौं" in msg)
        check("message lists 2 products with codes", msg.count("• ") == 2 and "(VL" in msg and "(VU" in msg, msg)
        check("message carries the expo tag", "Via: Kathmandu Expo" in msg)
        link = msg.split("My selection: ")[1].strip()
        check("selection link is one unbroken word", " " not in link and "\n" not in link, link)
        q = parse_qs(urlparse(link).query)
        check("selection link has codes + source", len(q.get("e", [""])[0].split(",")) == 2 and q.get("s") == ["NEP-DEC26"], q)
        # coming back from WhatsApp (page reloads) keeps the selection
        await pg.goto(BASE + "#lite"); await pg.reload(); await pg.wait_for_selector("tbody tr")
        check("selection survives the trip to WhatsApp", (await pg.inner_text("#cnt")) == "2")
        check("selected rows still ticked after reload", await pg.locator("tr.sel").count() == 1)
        await pg.click("#dock button"); await pg.click(".sel-list button >> nth=0")
        check("remove from list works", (await pg.inner_text("#cnt")) == "1")
        # skip
        await pg.evaluate("closeSheet()"); await pg.wait_for_timeout(400); await pg.click("#dock button")
        url, msg2 = await capture_wa(pg, lambda: pg.click("button.skip"))
        await pg.wait_for_timeout(300)
        check("skip sends without details", msg2.startswith("Hi Vivcon,\nI'm interested in:"), msg2[:60])
        check("form remembers last name", (await pg.input_value("input[data-f=Name]")) == "Rām & Sons #1 😀")
        await ctx.close()

        # 3. enquiry view (salesman link)
        ctx, pg = await new_page(b, 390, 844)
        await pg.goto(link.replace(urlparse(link).scheme + "://" + urlparse(link).netloc + "/", BASE).replace(BASE + "vivcon-catalog/", BASE))
        await pg.wait_for_selector(".enq .card")
        check("enquiry view shows 2 products", await pg.locator(".enq .card").count() == 2)
        check("enquiry view highlights 2 rows", await pg.locator(".enq tr.sel").count() == 2)
        check("enquiry view shows name + source", "Kathmandu Expo" in await pg.inner_text(".enq-head"))
        check("enquiry view hides the form", await pg.evaluate("document.getElementById('dock').hidden && document.getElementById('ov').hidden"))
        # hostile / broken links
        await pg.goto(BASE + "?e=XX999&n=%3Cimg%20src%3Dx%20onerror%3Dalert(1)%3E")
        await pg.wait_for_selector(".enq")
        check("unknown code → friendly note", "no longer" in (await pg.inner_text(".enq")).lower())
        check("name with HTML is not run", await pg.evaluate("!document.querySelector('.enq-head img')"))
        await pg.goto(BASE + "?e="); await pg.wait_for_selector("a.sc")
        check("empty e= falls back to home", await pg.locator("a.sc").count() == 4)
        await pg.goto(BASE + "#nonsense"); await pg.wait_for_selector("a.sc")
        check("unknown series → home", await pg.evaluate("!document.getElementById('home2').hidden"))
        check("no JS errors in enquiry view tests", not pg.errs, pg.errs[:3])
        await ctx.close()

        # 4. back button + long selection + failures
        ctx, pg = await new_page(b, 390, 844)
        await pg.route("**/wa.me/**", lambda r: r.fulfill(status=204))
        await pg.goto(BASE); await pg.wait_for_selector("a.sc")
        await pg.click("a.sc >> nth=2"); await pg.wait_for_selector("tbody tr")
        await pg.go_back(); await pg.wait_for_timeout(400)
        check("back returns to home", await pg.evaluate("!document.getElementById('home2').hidden"))
        await pg.goto(BASE + "#lite"); await pg.wait_for_selector("tbody tr")
        n = await pg.locator("tbody tr").count()
        for i in range(0, n, 2):
            await pg.evaluate("i => document.querySelectorAll('tbody tr')[i].scrollIntoView({block:'center'})", i)
            await pg.locator("tbody tr").nth(i).click()
        await pg.click("#dock button")
        url, msg = await capture_wa(pg, lambda: pg.click("button.skip"))
        check("big selection: WhatsApp link stays short and keeps the selection link", len(url) < 2200 and "My selection: " in msg, f"{len(url)} chars, {msg.count('• ')} items")
        await ctx.close()
        # storage blocked (private mode) + catalogue fails to load
        ctx, pg = await new_page(b, 390, 844)
        await pg.add_init_script("Object.defineProperty(window,'localStorage',{get(){throw new Error('blocked')}});Object.defineProperty(window,'sessionStorage',{get(){throw new Error('blocked')}});")
        await pg.goto(BASE + "?src=NEP-DEC26"); await pg.wait_for_selector("a.sc", timeout=5000)
        check("works with storage blocked (private mode)", not pg.errs, pg.errs[:2])
        await ctx.close()
        ctx, pg = await new_page(b, 390, 844)
        await pg.route("**/catalog.json*", lambda r: r.abort())
        await pg.goto(BASE); await pg.wait_for_timeout(1500)
        check("catalogue load failure shows a message", "try again" in (await pg.inner_text("body")).lower())
        await ctx.close()
        await b.close()

    w = max(len(r[0]) for r in results)
    fails = [r for r in results if not r[1]]
    for name, ok, info in results:
        if not ok: print(f"FAIL  {name}  {info}")
    print(f"\n{len(results) - len(fails)}/{len(results)} passed")
    sys.exit(1 if fails else 0)

asyncio.run(main())
