"""Run against localhost or the signed-out public release. Saves separate V2 screenshots."""
from pathlib import Path
from time import perf_counter
import sys
from playwright.sync_api import sync_playwright
import browser_demo as demo

url=sys.argv[1]
public=url.startswith("https://")
out=Path("docs/screenshots/v2")
out.mkdir(exist_ok=True)
def wait(text):
    f.get_by_text(text,exact=False).first.wait_for(state="visible",timeout=60000)
    p.wait_for_timeout(600)
def snap(name,target=None):
    if target:target.evaluate("e=>e.scrollIntoView({block:'center'})")
    p.wait_for_timeout(750)
    assert not f.locator('[data-testid="stException"]').count(),f.locator('[data-testid="stException"]').first.inner_text()[:100]
    assert f.evaluate("document.documentElement.scrollWidth<=window.innerWidth")
    p.screenshot(path=out/(name+".png"))
    print(name,flush=True)
def nav(label,title):
    link=f.get_by_text(label,exact=True).first
    if not link.is_visible() or link.bounding_box()["x"]<0:
        f.locator('[data-testid="stExpandSidebarButton"]').first.click()
    link.click()
    wait(title)
    if width<700 and link.is_visible() and link.bounding_box()["x"]>=0:
        close=f.locator('[data-testid="stSidebarCollapseButton"]')
        if close.count() and close.first.bounding_box()["x"]>0:close.first.click()
def button(label):
    f.get_by_role("button",name=label,exact=True).first.click()
    p.wait_for_timeout(900)
def send(msg,expected):
    area=f.locator("textarea").last
    area.fill(msg)
    area.press("Enter")
    wait(expected)

with sync_playwright() as pw:
    b=pw.chromium.launch(channel="msedge",args=["--enable-unsafe-swiftshader"])
    for width in [1440,390]:
        prefix="mobile-" if width==390 else ""
        p=b.new_page(viewport={"width":width,"height":960},has_touch=width==390)
        p.set_default_timeout(15000)
        start=perf_counter()
        p.goto(url,wait_until="domcontentloaded",timeout=60000)
        f=p.main_frame
        if public:
            for i in range(100):
                found=[x for x in p.frames if x!=p.main_frame and x.get_by_text("New valuation",exact=True).count()]
                if found:
                    f=found[0]
                    break
                p.wait_for_timeout(450)
        wait("New valuation")
        f.locator('textarea').first.wait_for()
        print(width,"navigation to form",perf_counter()-start,flush=True)
        snap(prefix+"dashboard")
        panel=f.frame_locator("iframe").first
        canvas=panel.locator("canvas")
        canvas.wait_for()
        initial=canvas.screenshot()
        for body,color in [("SUV","Ocean blue"),("Hatchback","Garnet"),("Sedan","Pearl silver")]:
            panel.get_by_label("Illustrative body").select_option(label=body)
            panel.get_by_label("Paint finish").select_option(label=color)
            panel.get_by_role("button",name="Rotate left").click()
            panel.get_by_role("button",name="Zoom in").click()
            assert canvas.screenshot()!=initial
            panel.get_by_role("button",name="Reset").click()
            snap(prefix+body)
        if width==1440:
            demo.valuation(f,False)
            ask=f.get_by_role("textbox",name="Seller asking price · PKR")
            ask.fill("55 lakh")
            ask.press("Tab")
            wait("Above historical")
            snap("deal",ask)
            snap("interval",f.get_by_text("90% statistical",exact=False).first)
        nav("02 / AI Concierge","Your personal automotive concierge.")
        snap(prefix+"concierge")
        if width==1440:
            button("Mere paas 50 lakh ka budget hai. Automatic sedan chahiye.")
            wait("historical ads")
            snap("budget",f.get_by_text("historical ads").first)
            button("Clear conversation")
            button("Toyota Corolla 2018 ki price kya hogi?")
            wait("tafseel")
            snap("roman",f.get_by_text("tafseel").first)
            send("automatic petrol 1600cc, 85 hazar chali hai aur Lahore mein hai","Transfer to Valuation")
            wait("5,144,341")
            snap("tool-value",f.get_by_text("Transfer to Valuation").first)
            button("Transfer to Valuation")
            wait("8 of 8")
        nav("03 / Compare & Simulate","Copy valuation")
        if width==1440:
            button("Copy valuation")
            button("Copy vehicle 1")
            wait("Historical estimates")
            field=f.get_by_role("textbox",name="Mileage km").nth(1)
            field.fill("55000")
            field.press("Tab")
            p.wait_for_timeout(3200)

            wait("5,249,331")
            snap("simulation",field)
            snap("comparison",f.get_by_text("Historical estimates").first)
        else:snap("mobile-compare")
        for a,t,n in [("04 / Analytics","Model performance","analytics"),("05 / Market","Historical listings","market"),("06 / System","Inside AxleWorth","system")]:
            nav(a,t)
            snap(prefix+n)
            if n=="analytics" and width==1440:snap("importance",f.get_by_text("Importance measure").first)
        p.close()
    b.close()
