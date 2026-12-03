import json, sys
from playwright.sync_api import sync_playwright

CHROME = "/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
URL = "https://isafit-kr.pages.dev/?v=ai14-mobile"
OUT = "/workspace/work/isafit/test/"
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1"

report = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    import os
    WIDTHS = [tuple(map(int, x.split("x"))) for x in os.environ.get("WIDTHS","375x812,390x844,320x640").split(",")]
    for w, h in WIDTHS:
        ctx = b.new_context(viewport={"width": w, "height": h}, is_mobile=True,
                            device_scale_factor=2, has_touch=True, locale="ko-KR", user_agent=UA)
        pg = ctx.new_page()
        cerr, perr, failed = [], [], []
        pg.on("console", lambda m: cerr.append(m.text) if m.type == "error" else None)
        pg.on("pageerror", lambda e: perr.append(str(e)))
        pg.on("requestfailed", lambda r: failed.append({"url": r.url[:120], "err": str(r.failure)}))
        pg.goto(URL, wait_until="load", timeout=60000)
        pg.wait_for_timeout(2000)
        key = f"{w}x{h}"
        res = {"home_overflow": pg.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: innerWidth})")}

        # 새 프로젝트
        pg.get_by_role("button", name="새 이사 프로젝트").click()
        pg.wait_for_timeout(600)
        pg.get_by_placeholder("예: 새집 후보 A").fill("모바일 점검")
        pg.get_by_placeholder("예: 경남 김해시").fill("경남 김해시")
        pg.get_by_placeholder("예: 부원역푸르지오").fill("부원역푸르지오")
        pg.get_by_placeholder("예: 84㎡ / 34평").fill("84㎡")
        pg.get_by_role("button", name="만들기").click()
        pg.wait_for_timeout(1500)
        if not pg.eval_on_selector("#detail", "d => d.open"):
            pg.get_by_text("모바일 점검").first.click()
            pg.wait_for_timeout(1500)
        res["opened"] = pg.eval_on_selector("#detail", "d => d.open")

        # 단지 검색(실 API 경유)
        pg.click("#searchPlan")
        pg.wait_for_timeout(8000)
        res["apt_result"] = pg.inner_text("#aptResults")[:200]
        res["apt_buttons"] = pg.eval_on_selector_all("#aptResults button", "els => els.length")

        # 도면 자동 찾기(이미지 검색 API 경유)
        pg.click("#loadFloorplan")
        pg.wait_for_timeout(12000)
        res["fp_status"] = pg.inner_text("#aiStatus")[:200] if pg.query_selector("#aiStatus") else None
        res["fp_cards"] = pg.eval_on_selector_all("#fpGrid .fpcard", "els => els.length")

        res["detail_overflow"] = pg.evaluate("() => ({sw: document.querySelector('#detail') ? document.querySelector('#detail').scrollWidth : null, iw: innerWidth, body: document.body.scrollWidth})")
        pg.screenshot(path=OUT + f"live-mobile-{w}.png", full_page=False)

        # 리포트 탭
        pg.click('.tabbar [data-tab="report"]')
        pg.wait_for_timeout(800)
        res["report_overflow"] = pg.evaluate("() => document.body.scrollWidth")
        pg.screenshot(path=OUT + f"live-mobile-{w}-report.png")

        # 서비스 워커·매니페스트
        res["sw"] = pg.evaluate("async () => { const r = await navigator.serviceWorker.getRegistration(); return r ? (r.active ? 'active' : (r.installing ? 'installing' : 'waiting')) : 'none' }")
        res["manifest"] = pg.evaluate("async () => { const l = document.querySelector('link[rel=manifest]'); if(!l) return null; const r = await fetch(l.href); const j = await r.json(); return {status: r.status, name: j.name, icons: j.icons.length, display: j.display} }")

        res["console_errors"] = cerr
        res["pageerrors"] = perr
        res["failed"] = failed
        report[key] = res
        ctx.close()
    b.close()

print(json.dumps(report, ensure_ascii=False, indent=1))
