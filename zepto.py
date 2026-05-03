import asyncio
import sys
import json
import os

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from playwright.async_api import async_playwright

COOKIES_FILE = "cookies/zepto_cookies.json"

async def save_cookies(context):
    cookies = await context.cookies()
    with open(COOKIES_FILE, "w") as f:
        json.dump(cookies, f)
    print("✅ Cookies saved!")

async def load_cookies(context):
    if os.path.exists(COOKIES_FILE):
        try:
            with open(COOKIES_FILE, "r") as f:
                cookies = json.load(f)
            if cookies:
                await context.add_cookies(cookies)
                print(f"✅ Loaded {len(cookies)} cookies!")
                return True
        except:
            print("⚠️ Cookies corrupted, run setup.py again")
            return False
    print("⚠️ No cookies found - run setup.py first!")
    return False

async def inject_localstorage(page):
    ls_file = "cookies/zepto_localstorage.json"
    if os.path.exists(ls_file):
        with open(ls_file, "r") as f:
            local_storage = json.load(f)
        
        for key, value in local_storage.items():
            await page.evaluate(f"""() => {{
                localStorage.setItem({json.dumps(key)}, {json.dumps(value)});
            }}""")
        
        await page.reload()
        await asyncio.sleep(3)
        print("✅ Address loaded from storage!")
    else:
        print("⚠️ No localStorage found - run setup.py first!")

async def handle_login(page, context):
    print("🔐 Opening Zepto...")
    await page.goto("https://www.zepto.com")
    await asyncio.sleep(3)
    
    # Inject localStorage for address
    await inject_localstorage(page)
    await asyncio.sleep(2)

    try:
        await page.wait_for_selector(
            'button:has-text("Login"), button:has-text("Sign in")',
            timeout=4000
        )
        print("📱 Please login manually in the browser...")
        print("👉 Enter phone → OTP → Homepage loads → press Enter here...")
        input()
        await asyncio.sleep(3)
        await save_cookies(context)
        print("✅ Session saved!")
    except:
        print("✅ Already logged in!")

async def handle_location(page):
    try:
        location_btn = await page.wait_for_selector(
            'button:has-text("Select Location")',
            timeout=5000
        )
        await location_btn.click()
        await asyncio.sleep(2)

        try:
            saved_address = await page.wait_for_selector(
                'button[class*="u-flex"][class*="u-items-center"]',
                timeout=5000
            )
            await saved_address.click()
            print("✅ Auto selected saved address!")
            await asyncio.sleep(2)
        except:
            print("📍 Please click your address in browser then press Enter...")
            input()
            await asyncio.sleep(2)

    except:
        print("✅ Location already set!")

async def search_and_add_item(page, item: dict) -> bool:
    name = item["name"]
    quantity = item.get("quantity", "1")

    print(f"🔍 Searching for: {name}")

    try:
        await page.goto("https://www.zepto.com")
        await asyncio.sleep(3)

        # Handle location popup if appears
        await handle_location(page)

        # Click search bar
        search_link = await page.wait_for_selector(
            'a[class*="flex"][class*="items-center"][class*="rounded"]',
            timeout=10000
        )
        await search_link.click()
        await asyncio.sleep(2)

        # Type in search input
        search_input = await page.wait_for_selector(
            'input[type="text"], input[type="search"], input:not([type="hidden"])',
            timeout=10000
        )
        await search_input.fill(name)
        await asyncio.sleep(2)
        await search_input.press("Enter")
        await asyncio.sleep(5)

        await page.screenshot(path=f"screenshots/{name.replace(' ', '_')}_results.png")

        # Click first ADD button
        add_buttons = await page.query_selector_all('button.ciE0m4')

        if not add_buttons:
            add_buttons = await page.query_selector_all('button:has-text("ADD")')

        if not add_buttons:
            print(f"❌ No ADD button found for: {name}")
            return False

        await add_buttons[0].click()
        print(f"✅ Added {name} to cart!")
        await asyncio.sleep(2)

        # Handle quantity > 1
        qty = int(''.join(filter(str.isdigit, str(quantity))) or 1)
        print(f"🔢 Setting quantity to: {qty}")
        
        if qty > 1:
            for i in range(qty - 1):
                try:
                    # Plus button is class cG8zC0
                    plus_buttons = await page.query_selector_all('button.cG8zC0')
                    if plus_buttons and len(plus_buttons) >= 2:
                        await plus_buttons[1].click()  # index 1 is + (index 0 is -)
                        print(f"  ➕ Quantity set to {i + 2}")
                        await asyncio.sleep(0.8)
                    else:
                        print("❌ Plus button not found")
                        break
                except Exception as e:
                    print(f"❌ Quantity error: {e}")
                    break

        return True

    except Exception as e:
        print(f"❌ Error adding {name}: {str(e)}")
        return False

async def go_to_cart(page):
    print("🛒 Going to cart...")
    try:
        cart_btn = await page.wait_for_selector(
            'button:has-text("Cart"), a[href*="cart"]',
            timeout=10000
        )
        await cart_btn.click()
        await asyncio.sleep(3)
        await page.screenshot(path="screenshots/cart.png")
        print("📸 Cart screenshot saved!")
        return True
    except Exception as e:
        print(f"❌ Error going to cart: {str(e)}")
        return False

async def place_order_cod(items: list) -> dict:
    os.makedirs("screenshots", exist_ok=True)
    
    result = {
        "success": False,
        "screenshot": None,
        "message": ""
    }
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )
        
        page = await context.new_page()
        
        try:
            await load_cookies(context)
            
            await page.goto("https://www.zepto.com")
            await asyncio.sleep(2)
            await inject_localstorage(page)
            await asyncio.sleep(3)
            
            # Click cart button
            print("🛒 Opening cart...")
            cart_btn = await page.wait_for_selector(
                'button:has-text("Cart")',
                timeout=10000
            )
            await cart_btn.click()
            await asyncio.sleep(3)
            
            await page.screenshot(path="screenshots/checkout_cart.png")
            
            # Click Proceed/Checkout button
            print("💳 Going to checkout...")
            proceed_btn = await page.wait_for_selector(
                'button:has-text("Proceed"), button:has-text("Checkout"), button:has-text("Place Order"), button:has-text("Continue")',
                timeout=10000
            )
            await proceed_btn.click()
            await asyncio.sleep(4)
            
            await page.screenshot(path="screenshots/checkout_page.png")
            
            # Select COD
            print("💵 Selecting COD...")
            try:
                cod_option = await page.wait_for_selector(
                    'div:has-text("Cash on Delivery"), input[value*="cod"], input[value*="COD"], div:has-text("COD")',
                    timeout=8000
                )
                await cod_option.click()
                await asyncio.sleep(2)
                print("✅ COD selected!")
            except:
                print("⚠️ COD auto-select failed - might already be selected")
            
            await page.screenshot(path="screenshots/cod_selected.png")
            
            # Click final Place Order button
            print("🚀 Placing order...")
            place_btn = await page.wait_for_selector(
                'button:has-text("Place Order"), button:has-text("Confirm Order"), button:has-text("Pay on Delivery")',
                timeout=10000
            )
            await place_btn.click()
            await asyncio.sleep(5)
            
            await page.screenshot(path="screenshots/order_placed.png")
            print("✅ Order placed!")
            
            result["success"] = True
            result["screenshot"] = "screenshots/order_placed.png"
            result["message"] = "Order placed successfully!"
            
        except Exception as e:
            print(f"❌ Checkout error: {str(e)}")
            await page.screenshot(path="screenshots/checkout_error.png")
            result["screenshot"] = "screenshots/checkout_error.png"
            result["message"] = f"Error: {str(e)}"
        
        finally:
            await asyncio.sleep(3)
            await browser.close()
    
    return result

async def run_zepto_automation(items: list) -> dict:
    os.makedirs("screenshots", exist_ok=True)

    result = {
        "success": False,
        "added_items": [],
        "failed_items": [],
        "cart_screenshot": None
    }

    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context(
            viewport={"width": 1280, "height": 720},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        )

        page = await context.new_page()

        try:
            await load_cookies(context)
            await handle_login(page, context)

            # Add each item
            for item in items:
                success = await search_and_add_item(page, item)
                if success:
                    result["added_items"].append(item["name"])
                else:
                    result["failed_items"].append(item["name"])
                await asyncio.sleep(1)

            # Go to cart
            await go_to_cart(page)
            result["cart_screenshot"] = "screenshots/cart.png"
            result["success"] = True

        except Exception as e:
            print(f"❌ Automation error: {str(e)}")

        finally:
            await asyncio.sleep(5)
            await browser.close()

    return result