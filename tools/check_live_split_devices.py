"""Check the published exam centre with an isolated, short-lived learner."""
import json
import os
import secrets
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

SITE = "https://simonrj.github.io/-summit-one-narrator/"
PROJECT = "https://dyidjdagwdvsczudkryt.supabase.co"
FIXTURE = Path(os.environ["RUNNER_TEMP"]) / "summit-device-fixture.json"

def admin(path, method="GET", body=None):
    key = os.environ["SUPABASE_SERVICE_ROLE_KEY"]
    headers = {"apikey": key, "Authorization": "Bearer " + key, "Content-Type": "application/json"}
    request = Request(PROJECT + path, data=json.dumps(body).encode() if body is not None else None,
                      method=method, headers=headers)
    with urlopen(request, timeout=25) as response:
        raw = response.read()
        return json.loads(raw) if raw else None

def create():
    name = "device-qa-" + secrets.token_hex(10)
    password = secrets.token_urlsafe(36)
    email = name + "@summit-one.local"
    account = admin("/auth/v1/admin/users", "POST", {"email":email, "password":password,
                    "email_confirm":True, "app_metadata":{"summit_fixture":name}})
    FIXTURE.write_text(json.dumps({"id":account["id"],"name":name,"password":password}), encoding="utf8")
    path = "/rest/v1/profiles"
    if not admin(path + "?select=id&id=eq." + account["id"]):
        admin(path,"POST",{"id":account["id"],"learner_name":name})

def cleanup():
    if not FIXTURE.exists():
        return
    f = json.loads(FIXTURE.read_text(encoding="utf8"))
    path = "/auth/v1/admin/users/" + f["id"]
    user = admin(path)
    assert user["email"] == f["name"]+"@summit-one.local" and user["app_metadata"]["summit_fixture"] == f["name"]
    admin(path, "DELETE")
    FIXTURE.unlink()

def browser_test():
    from playwright.sync_api import sync_playwright, expect
    f = json.loads(FIXTURE.read_text(encoding="utf8"))
    with sync_playwright() as pw:
        if sys.platform == "win32":
            profiles = [("PC Chrome",pw.chromium,{"viewport":{"width":1440,"height":900}})]
        else:
            profiles = [(model + " " + direction,pw.webkit,dict(pw.devices[model],viewport=viewport))
                        for model,w,h in [("iPhone 13",390,664),(next(name for name in pw.devices if name.startswith("iPad") and "landscape" not in name.lower()),810,1080)]
                        for direction,viewport in [("portrait",{"width":w,"height":h}),("landscape",{"width":h,"height":w})]]
        for profile,engine,options in profiles:
            browser = engine.launch(channel="chrome") if sys.platform=="win32" else engine.launch()
            try:
                options.pop("default_browser_type",None)
                page = browser.new_page(**options)
                page.set_default_timeout(35000)
                page.goto(SITE+"login.html?next=tests.html%3Fsection%3Dspeed")
                page.locator("#loginName").fill(f["name"])
                page.locator("#password").fill(f["password"])
                page.locator("#signIn").click()
                page.wait_for_url("**/tests.html?section=speed")
                for section in ("speed","depth"):
                    if section=="depth":
                        page.goto(SITE+"tests.html?section=depth")
                    expect(page.locator(".amc-set-summary h2")).to_have_text("30 of 30 reviewed sets available")
                    expect(page.locator(".test-card")).to_have_count(30)
                    button=page.locator('.startExam[data-id="summit-amc-'+section+'-original-30"]')
                    button.click()
                    expect(page.locator("#confirmStart")).to_be_visible()
                    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
                    page.locator("#cancelStart").click()
                page.reload()
                expect(page.locator(".test-card")).to_have_count(30)
                if profile == profiles[-1][0]:
                    page.locator('.startExam[data-id="summit-amc-depth-original-30"]').click()
                    page.locator("#confirmStart").click()
                    def open_question(index):
                        target = page.locator('[data-q="'+str(index)+'"]')
                        target.wait_for(state="attached")
                        if not target.is_visible():
                            page.locator("#menuToggle").click()
                        target.click()
                    open_question(0)
                    page.locator('[data-choice="B"]').click()
                    expect(page.locator('[data-choice="B"]')).to_have_attribute("aria-pressed","true")
                    open_question(5)
                    page.locator("#integerInput").fill("123")
                    page.locator("#saveInteger").click()
                    expect(page.locator("#saveState")).to_have_text("Saved")
                    page.reload()
                    if not page.locator('[data-q="0"]').count():
                        resume = page.get_by_role("button",name="Resume timed attempt")
                        if resume.count():
                            resume.click()
                    open_question(0)
                    expect(page.locator('[data-choice="B"]')).to_have_attribute("aria-pressed","true")
                    open_question(5)
                    expect(page.locator("#integerInput")).to_have_value("123")
                    print(profile + " restored both saved answer types after reload",flush=True)
                print(profile + " passed live password login, both complete catalogues, Set 30 preview, layout and session reload",flush=True)
            finally:
                browser.close()

if __name__=="__main__":
    {"create":create,"test":browser_test,"cleanup":cleanup}[sys.argv[1]]()
