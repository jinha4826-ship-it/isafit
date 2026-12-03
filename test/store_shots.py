import json, os, sys
from playwright.sync_api import sync_playwright

CHROME = "/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
URL = sys.argv[1] if len(sys.argv) > 1 else "file:///workspace/work/isafit/index.html"
OUT = "/workspace/work/isafit/store/"
os.makedirs(OUT, exist_ok=True)

SEED = {
    "projects": [{
        "id": "p1", "name": "부원역푸르지오 84㎡", "area": "경남 김해시", "aptName": "부원역푸르지오",
        "aptSize": "84㎡", "memo": "",
        "entryWidth": 850, "entry": {"w": 850, "h": 2000},
        "elevator": {"use": True, "w": 1000, "d": 1200, "h": 2100}, "stairs": True, "crane": False,
        "rooms": [
            {"id": "r1", "name": "거실", "w": 4500, "d": 4200,
             "win": {"top": True, "right": True}, "out": {"bottom": True}, "winW": 1600,
             "door": {"wall": "bottom", "pos": .35, "width": 800, "swing": "in", "hinge": "start"},
             "items": [
                 {"id": "i1", "fid": "f1", "name": "4인 소파", "type": "소파", "w": 2400, "d": 950, "h": 800, "x": 300, "y": 250, "rot": 0},
                 {"id": "i2", "fid": "f2", "name": "양문형 냉장고", "type": "냉장고", "w": 912, "d": 920, "h": 1800, "x": 3350, "y": 2950, "rot": 0},
                 {"id": "i4", "fid": "f4", "name": "6인 식탁", "type": "식탁", "w": 1800, "d": 850, "h": 750, "x": 1500, "y": 1600, "rot": 0}
             ]},
            {"id": "r2", "name": "침실", "w": 3300, "d": 3000, "win": {"left": True}, "out": {"top": True}, "winW": 1400,
             "door": {"wall": "bottom", "pos": .5, "width": 750, "swing": "in", "hinge": "start"},
             "items": [{"id": "i3", "fid": "f3", "name": "퀸 침대", "type": "침대", "w": 1500, "d": 2000, "h": 600, "x": 100, "y": 80, "rot": 0}]},
        ],
    }],
    "furniture": [
        {"id": "f1", "type": "소파", "name": "4인 소파", "w": 2400, "d": 950, "h": 800, "memo": ""},
        {"id": "f2", "type": "냉장고", "name": "양문형 냉장고", "w": 912, "d": 920, "h": 1800, "memo": ""},
        {"id": "f3", "type": "침대", "name": "퀸 침대", "w": 1500, "d": 2000, "h": 600, "memo": ""},
        {"id": "f4", "type": "식탁", "name": "6인 식탁", "w": 1800, "d": 850, "h": 750, "memo": ""},
    ],
}

results = {}
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 360, "height": 640}, is_mobile=True,
                        device_scale_factor=3, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    errs, cerrs = [], []
    pg.on("pageerror", lambda e: errs.append("PAGEERROR: " + str(e)))
    pg.on("console", lambda m: cerrs.append(m.text) if m.type == "error" else None)
    pg.goto(URL, wait_until="load", timeout=45000)
    pg.evaluate("d=>localStorage.setItem('isafit-v1',JSON.stringify(d))", SEED)
    pg.reload(wait_until="load")
    pg.wait_for_timeout(1200)
    results["home"] = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: innerWidth, text: document.body.innerText.slice(0,300)})")
    pg.screenshot(path=OUT + "screenshot-1.png")

    # 프로젝트 열기
    try:
        pg.get_by_text("부원역푸르지오 84㎡").first.click()
        pg.wait_for_timeout(1500)
        pg.screenshot(path=OUT + "screenshot-2.png")
        results["opened"] = pg.evaluate("() => document.body.innerText.slice(0,400)")
        # 리포트 탭
        pg.click('.tabbar [data-tab="report"]')
        pg.wait_for_timeout(900)
        pg.screenshot(path=OUT + "screenshot-3.png")
        pg.click('.tabbar [data-tab="furn"]')
        pg.wait_for_timeout(700)
        pg.screenshot(path=OUT + "screenshot-4.png")
        results["overflow"] = pg.evaluate("() => ({sw: document.documentElement.scrollWidth, iw: innerWidth, bw: document.body.scrollWidth})")
    except Exception as e:
        results["open_error"] = str(e)

    results["console_errors"] = cerrs
    results["pageerrors"] = errs
    b.close()

print(json.dumps(results, ensure_ascii=False, indent=1))
