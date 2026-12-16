"""Optional Edge smoke test. Start Streamlit first. --live sends two examples to Groq."""
import sys
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageChops, ImageStat
from playwright.sync_api import sync_playwright

URL = "http://127.0.0.1:8501"
SHOTS=Path("results/colab/browser-checks")
FIELDS = [("Manufacturer","Toyota"), ("Model","Corolla"), ("Model year","2018"),
          ("Engine","1.6L"), ("Transmission","auto"), ("Fuel","Petrol"),
          ("Mileage","85 hazar km"), ("Listing city","Lahore")]


def viewer(page):
    panel = page.frame_locator("iframe").first
    canvas = panel.locator("canvas")
    canvas.wait_for()
    assert canvas.evaluate("el => getComputedStyle(el).touchAction") == "pan-y"
    def capture():
        page.wait_for_timeout(500)
        return Image.open(BytesIO(canvas.screenshot())).convert("RGB")
    def difference(a,b):
        return max(ImageStat.Stat(ImageChops.difference(a,b)).mean)
    original = capture()
    if page.viewport_size["width"]==1366:
        SHOTS.mkdir(parents=True,exist_ok=True)
        page.screenshot(path=SHOTS/"16-streamlit-dashboard.png")
    rect = canvas.bounding_box()
    x,y = rect["x"]+rect["width"]/2,rect["y"]+80
    page.mouse.move(x,y)
    page.mouse.down()
    page.mouse.move(x+rect["width"]/4,y,steps=4)
    page.mouse.up()
    rotated = capture()
    if page.viewport_size["width"]==1366:
        page.screenshot(path=SHOTS/"17-vehicle-orbit.png")
    turn=difference(original,rotated)
    panel.get_by_role("button",name="Zoom in").click()
    zoom=difference(rotated,capture())
    panel.get_by_role("button",name="Reset").click()
    reset=difference(original,capture())
    print("Mean pixel changes",turn,zoom,reset,flush=True)
    assert turn>1 and zoom>1 and reset<1
    print("Orbit, zoom and reset verified",flush=True)


def valuation(page, live):
    calculate=page.get_by_role("button",name="Calculate valuation")
    assert calculate.is_disabled()
    if live:
        for n,description in [(3,"Toyota Corolla 2018"),(8,"automatic petrol 1600cc, 85 hazar chali hai aur Lahore mein hai")]:
            area=page.locator("textarea").first
            area.fill(description)
            area.press("Tab")
            page.get_by_role("button",name="Extract Specifications").click()
            page.get_by_text(f"{n} of 8 specifications valid").first.wait_for()
            assert calculate.is_disabled()
    else:
        for n,(label,value) in enumerate(FIELDS,1):
            field=page.get_by_role("textbox",name=label,exact=label not in ["Engine","Mileage"])
            field.fill(value)
            field.press("Tab")
            page.get_by_text(f"{n} of 8 specifications valid").first.wait_for()
    page.get_by_text("I confirm all eight specifications").first.click()
    calculate.click()
    price=page.get_by_text("Estimated listing price").first
    price.wait_for()
    page.get_by_text("SHAP · baseline").first.wait_for()
    print("Live" if live else "Manual",price.inner_text(),flush=True)
    return price.inner_text()


def check(page,width):
    assert page.evaluate("document.documentElement.scrollWidth")<=width
    assert page.locator("img").evaluate_all("els=>els.every(e=>e.naturalWidth>0)")


if __name__=="__main__":
    with sync_playwright() as pw:
        browser=pw.chromium.launch(channel="msedge",args=["--enable-unsafe-swiftshader"])
        prices=set()
        for width in (1366,390,768,1920):
            page=browser.new_page(viewport={"width":width,"height":900},has_touch=width<=768)
            page.set_default_timeout(75000)
            page.goto(URL)
            print(width,flush=True)
            viewer(page)
            prices.add(valuation(page,width==1366 and "--live" in sys.argv))
            check(page,width)
            for nav,title in [("04 / Analytics","Model performance"),("05 / Market","Historical listings"),("06 / System","Inside AxleWorth")]:
                if page.get_by_text(nav,exact=True).first.bounding_box()["x"]<0:
                    page.locator('[data-testid="stExpandSidebarButton"]').first.click()
                page.get_by_text(nav,exact=True).first.click()
                page.get_by_text(title,exact=True).first.wait_for()
                page.wait_for_timeout(1400)
                check(page,width)
                assert not page.locator('[data-testid="stException"]').count()
                print(nav,flush=True)
            page.close()
        assert len(prices)==1
        browser.close()
        browser=pw.chromium.launch(channel="msedge",args=["--disable-webgl"])
        page=browser.new_page()
        page.goto(URL)
        page.frame_locator("iframe").first.get_by_text("static view").wait_for(timeout=30000)
        print("WebGL fallback verified")
        browser.close()
