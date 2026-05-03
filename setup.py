import asyncio
import sys
import json
import os

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from playwright.async_api import async_playwright

COOKIES_FILE = "cookies/zepto_cookies.json"

async def setup():
    os.makedirs("cookies", exist_ok=True)
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        page = await context.new_page()
        await page.goto("https://www.zepto.com")
        await asyncio.sleep(3)
        
        print("=" * 50)
        print("🔐 ZEPTO ONE TIME SETUP")
        print("=" * 50)
        print("\n👉 STEP 1: Login with your phone number + OTP")
        print("👉 STEP 2: Select your delivery address")
        print("👉 STEP 3: Make sure you can see Zepto homepage")
        print("👉 STEP 4: Come back here and press Enter")
        print("\n⏳ Waiting for you to complete setup...")
        input()
        
        await asyncio.sleep(2)
        
        # Save cookies
        cookies = await context.cookies()
        with open(COOKIES_FILE, "w") as f:
            json.dump(cookies, f)
        
        # Save localStorage too
        local_storage = await page.evaluate("""() => {
            let data = {};
            for (let i = 0; i < localStorage.length; i++) {
                let key = localStorage.key(i);
                data[key] = localStorage.getItem(key);
            }
            return data;
        }""")
        
        with open("cookies/zepto_localstorage.json", "w") as f:
            json.dump(local_storage, f)
        
        print(f"✅ Saved {len(cookies)} cookies!")
        print(f"✅ Saved {len(local_storage)} localStorage items!")
        
        # Verify by checking page
        title = await page.title()
        url = page.url
        print(f"✅ Current page: {title[:50]}")
        print(f"✅ URL: {url}")
        
        await asyncio.sleep(2)
        await page.screenshot(path="screenshots/setup_done.png")
        print("📸 Screenshot saved at screenshots/setup_done.png")
        
        await browser.close()
        print("\n✅ Setup complete! Run test_zepto.py now!")

asyncio.run(setup())