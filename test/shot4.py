import json
from playwright.sync_api import sync_playwright
CHROME = "/workspace/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome"
OUT = "/workspace/work/isafit/store/"
import importlib.util
spec = importlib.util.spec_from_file_location("ss", "/workspace/work/isafit/test/store_shots.py")
# reuse SEED by importing module-level SEED without running (guard: it runs on import) -> redefine
SEED = None
with open("/workspace/work/isafit/test/store_shots.py") as f:
    src = f.read()
ns = {}
exec(src.split("results = {}")[0].replace('URL = sys.argv[1] if len(sys.argv) > 1 else "file:///workspace/work/isafit/index.html"', 'URL="file:///workspace/work/isafit/index.html"').replace("import json, os, sys","import json, os, sys"), ns)
SEED = ns["SEED"]
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path=CHROME, args=["--no-sandbox"])
    ctx = b.new_context(viewport={"width": 360, "height": 640}, is_mobile=True, device_scale_factor=3, has_touch=True, locale="ko-KR")
    pg = ctx.new_page()
    errs=[]
    pg.on("pageerror", lambda e: errs.append(str(e)))
    pg.goto("file:///workspace/work/isafit/index.html", wait_until="load")
    pg.evaluate("d=>localStorage.setItem('isafit-v1',JSON.stringify(d))", SEED)
    pg.reload(wait_until="load"); pg.wait_for_timeout(1200)
    pg.get_by_text("부원역푸르지오 84㎡").first.click(); pg.wait_for_timeout(1200)
    pg.click('.tabbar [data-tab="report"]'); pg.wait_for_timeout(600)
    pg.get_by_role("button", name="요약 리포트 이미지(PNG) 저장").click()
    pg.wait_for_timeout(2500)
    pg.screenshot(path=OUT+"screenshot-4.png")
    print(json.dumps({"errs": errs, "text": pg.inner_text("body")[:200]}, ensure_ascii=False))
    b.close()
