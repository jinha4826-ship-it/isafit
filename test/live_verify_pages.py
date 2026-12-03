import json, sys
from playwright.sync_api import sync_playwright

CHROME = "/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
URL = "https://isafit-kr.pages.dev/"
OUT = "/workspace/work/isafit/test/"

def run(width, height, label, shot):
    console, errors, failed = [], [], []
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
        page = b.new_page(viewport={"width": width, "height": height},
                          device_scale_factor=2 if width < 500 else 1,
                          is_mobile=width < 500, has_touch=width < 500)
        page.on("console", lambda m: console.append({"type": m.type, "text": m.text}))
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("requestfailed", lambda r: failed.append({"url": r.url, "err": r.failure}))
        resp = page.goto(URL, wait_until="load", timeout=45000)
        page.wait_for_timeout(2500)
        info = {
            "label": label,
            "status": resp.status if resp else None,
            "final_url": page.url,
            "title": page.title(),
            "build_tag": page.eval_on_selector('meta[name="isafit-build"]', 'e => e.content'),
            "lang": page.eval_on_selector("html", "e => e.lang"),
            "h1": page.eval_on_selector("h1", "e => e.innerText"),
            "body_chars": page.evaluate("document.body.innerText.length"),
            "console": console,
            "console_errors": [c for c in console if c["type"] == "error"],
            "pageerrors": errors,
            "failed_requests": failed,
        }
        # basic interaction: open "new move project" modal
        try:
            page.click('text=새 이사 프로젝트', timeout=5000)
            page.wait_for_timeout(1200)
            info["new_project_modal"] = page.evaluate(
                "() => { const t = document.body.innerText; return {hasApt: t.includes('아파트') || t.includes('단지'), sample: t.slice(0, 400)}; }")
            page.screenshot(path=OUT + shot.replace('.png', '-modal.png'), full_page=False)
            page.keyboard.press("Escape")
            page.wait_for_timeout(500)
        except Exception as e:
            info["new_project_modal"] = {"error": str(e)}
        page.screenshot(path=OUT + shot, full_page=True)
        info["console_errors_after_interaction"] = [c for c in console if c["type"] == "error"]
        info["pageerrors_after_interaction"] = errors
        b.close()
    return info

results = [run(1440, 900, "desktop", "pages-live-desktop.png"),
           run(390, 844, "mobile", "pages-live-mobile.png")]
print(json.dumps(results, ensure_ascii=False, indent=1))
