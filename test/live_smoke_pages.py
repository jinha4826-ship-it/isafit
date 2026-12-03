import json
from playwright.sync_api import sync_playwright

CHROME = "/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
URL = "https://isafit-kr.pages.dev/"
OUT = "/workspace/work/isafit/test/"

console, errors, failed = [], [], []
with sync_playwright() as p:
    b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    page = b.new_page(viewport={"width": 1440, "height": 900})
    page.on("console", lambda m: console.append({"type": m.type, "text": m.text}))
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("requestfailed", lambda r: failed.append({"url": r.url, "err": r.failure}))
    page.goto(URL, wait_until="load", timeout=45000)
    page.wait_for_timeout(1500)

    page.get_by_role("button", name="새 이사 프로젝트").click()
    page.wait_for_timeout(600)
    page.get_by_placeholder("예: 새집 후보 A").fill("라이브 점검 프로젝트")
    page.get_by_placeholder("예: 경남 김해시").fill("경남 김해시")
    page.get_by_placeholder("예: 부원역푸르지오").fill("부원역푸르지오")
    page.get_by_placeholder("예: 84㎡ / 34평").fill("84㎡")
    page.get_by_role("button", name="만들기").click()
    page.wait_for_timeout(1500)
    after_create = page.evaluate("() => document.body.innerText")
    shots = {}
    page.screenshot(path=OUT + "pages-live-projcreated.png", full_page=False)

    # open the created project
    opened = None
    try:
        page.get_by_text("라이브 점검 프로젝트").first.click()
        page.wait_for_timeout(2000)
        opened = page.evaluate("() => document.body.innerText")[:900]
        page.screenshot(path=OUT + "pages-live-projopen.png", full_page=False)
    except Exception as e:
        opened = {"error": str(e)}

    # furniture quick-add on the home screen (check localStorage growth)
    stored = page.evaluate("() => ({keys: Object.keys(localStorage), sizes: Object.keys(localStorage).map(k=>[k,(localStorage.getItem(k)||'').length])})")

    print(json.dumps({
        "project_created": "라이브 점검 프로젝트" in after_create,
        "count_line": [l for l in after_create.split("\n") if "개" == l.strip()[-1:] or l.strip().endswith("개")][:5],
        "opened_text": opened,
        "storage": stored,
        "console_errors": [c for c in console if c["type"] == "error"],
        "pageerrors": errors,
        "failed_requests": failed,
    }, ensure_ascii=False, indent=1))
    b.close()
