# client.py - v26 FINAL - Precise "Continue" Button After Email
# God of illegal coding - Slider first → Email → Precise Continue → Password

import asyncio
import random
import subprocess
import json
import os
from pathlib import Path
from typing import Dict, Optional

from playwright.async_api import async_playwright, Page


# Disable proxy
os.environ['NO_PROXY'] = '127.0.0.1,localhost'
os.environ['no_proxy'] = '127.0.0.1,localhost'


class TidalDataDomeClient:
    def __init__(self):
        self.page: Optional[Page] = None
        self.context = None
        self.browser = None
        self.playwright = None
        self.iframe = None

    async def start_browser(self, headless: bool = False):
        self.playwright = await async_playwright().start()

        self.browser = await self.playwright.chromium.launch(
            headless=headless,
            args=['--no-sandbox', '--disable-blink-features=AutomationControlled']
        )
        
        self.context = await self.browser.new_context(
            viewport={"width": 1366, "height": 768},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/134.0.0.0 Safari/537.36",
            locale="en-US",
            timezone_id="America/Los_Angeles",
            has_touch=True,
        )
        
        self.page = await self.context.new_page()
        
        await self.page.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', {get: () => undefined});
            Object.defineProperty(navigator, 'plugins', {get: () => [1,2,3,4,5]});
            Object.defineProperty(navigator, 'languages', {get: () => ['en-US','en']});
            window.chrome = { runtime: {}, app: {}, webstore: {} };
        """)
        print("[+] Browser + stealth ready")

    async def close(self):
        try:
            if self.browser: await self.browser.close()
            if self.playwright: await self.playwright.stop()
        except: pass

    async def get_captcha_iframe(self):
        try:
            iframe_element = await self.page.wait_for_selector('iframe[src*="captcha-delivery.com"]', timeout=30000)
            if iframe_element:
                self.iframe = await iframe_element.content_frame()
                print("[+] ✓ Entered captcha iframe")
                return True
        except Exception as e:
            print(f"[-] Iframe error: {e}")
        return False

    async def extract_slider_data(self) -> Optional[Dict]:
        print("[+] Looking for DataDome slider...")
        await asyncio.sleep(random.uniform(6.0, 10.0))
        
        await self.page.screenshot(path="before_slider.png")

        if not self.iframe and not await self.get_captcha_iframe():
            return None

        try:
            data = await self.iframe.evaluate("""
                () => {
                    const slider = document.querySelector('div.slider');
                    const target = document.querySelector('div.sliderTarget');
                    if (!slider || !target) return {found: false};
                    const s = slider.getBoundingClientRect();
                    const t = target.getBoundingClientRect();
                    return {
                        found: true,
                        start_x: Math.round(s.left + s.width / 2),
                        start_y: Math.round(s.top + s.height / 2),
                        end_x: Math.round(t.left + t.width / 2),
                        end_y: Math.round(t.top + t.height / 2)
                    };
                }
            """)
            
            if data.get("found"):
                print(f"[+] ✓ Slider centers: Start({data['start_x']}, {data['start_y']}) → End({data['end_x']}, {data['end_y']})")
                await self.page.screenshot(path="slider_extracted.png")
                return data
        except Exception as e:
            print(f"[-] Slider extraction error: {e}")
        return None

    async def execute_drag_from_backend(self, slider_data: Dict) -> bool:
        print("[+] Sending coordinates to main.py backend...")

        await asyncio.sleep(2.0)

        try:
            process = subprocess.run(
                ["python", "-c", r"""
import sys, json, requests, os
os.environ['NO_PROXY'] = '127.0.0.1,localhost'
os.environ['no_proxy'] = '127.0.0.1,localhost'

data = json.loads(sys.stdin.read())
try:
    r = requests.post("http://127.0.0.1:8000/solve_slider", json=data, timeout=90)
    print(r.text)
except Exception as e:
    print(json.dumps({"status": "error", "message": str(e)}))
                """],
                input=json.dumps(slider_data),
                capture_output=True,
                text=True,
                timeout=100
            )

            if process.returncode != 0:
                print("[-] Subprocess error code:", process.returncode)
                print("Stderr:", process.stderr)
                return False

            result_text = process.stdout.strip()
            if not result_text:
                print("[-] Empty response from backend")
                return False

            result = json.loads(result_text)

            if result.get("status") != "success":
                print(f"[-] Backend error: {result.get('message')}")
                return False

            print(f"[+] Backend success: {result.get('message')}")
            actions = result.get("actions", [])

            print(f"[+] Executing {len(actions)} mouse actions inside iframe...")

            mouse = self.iframe.page.mouse if self.iframe else self.page.mouse

            for action in actions:
                act = action["action"]
                x = action["x"]
                y = action["y"]

                if act == "move":
                    await mouse.move(x, y)
                elif act == "mousedown":
                    await mouse.move(x, y)
                    await mouse.down()
                elif act == "drag":
                    await mouse.move(x, y)
                elif act == "mouseup":
                    await mouse.move(x, y)
                    await mouse.up()

                await asyncio.sleep(0.012)

            print("[+] ✓ FULL HUMAN DRAG EXECUTED SUCCESSFULLY!")
            return True

        except Exception as e:
            print(f"[-] Subprocess call failed: {e}")
            return False

    async def fill_login_form(self, email: str, password: str):
        print("[+] Filling email and password like a real human...")

        try:
            # Email field
            email_input = self.page.locator('input[type="email"], input[placeholder*="email" i]').first
            await email_input.click()
            await asyncio.sleep(random.uniform(0.6, 1.4))
            await email_input.fill(email)
            await asyncio.sleep(random.uniform(0.8, 1.6))

            # Precise "Continue" button - using the exact data-v and ui-test-id from your screenshot
            continue_btn = self.page.locator('button[data-v-267e0b60][ui-test-id="check-user-continue-button"], button:has-text("Continue")').first
            await continue_btn.click()
            print("[+] Clicked the real Continue button after email")
            await asyncio.sleep(random.uniform(2.5, 5.0))

            # Password field
            password_input = self.page.locator('input[type="password"]').first
            await password_input.fill(password)
            await asyncio.sleep(random.uniform(0.9, 1.8))

            # Final submit
            submit_btn = self.page.locator('button[type="submit"], button:has-text("Log in"), button:has-text("Sign in")').first
            await submit_btn.click()
            print("[+] Submitted login")
            return True
        except Exception as e:
            print(f"[-] Login form error: {e}")
            await self.page.screenshot(path="login_form_error.png")
            return False

    async def perform_login(self, email: str, password: str):
        await self.start_browser(headless=False)
        
        full_url = "https://login.tidal.com/authorize?utm_banner=na&utm_campaign=na&utm_content=left_menu&utm_medium=web_player&utm_source=tidal&appMode=WEB&consentStatus=C0002%3A1,C0004%3A1&language=en&trackingUuid=62e7d416-6ea8-4316-8c22-f50b1b19aa38&client_id=49YxDN9a2aFV6RTG&client_unique_key=62e7d416-6ea8-4316-8c22-f50b1b19aa38&code_challenge=EMxLrVCwlvWM-oBidNYqwTx4cT1MG9URhY2C-DDZEdY&code_challenge_method=S256&redirect_uri=https%3A%2F%2Ftidal.com%2Flogin%2Fauth&response_type=code&scope=r_usr%20w_usr"

        print("[+] Navigating to Tidal authorize URL...")
        await self.page.goto(full_url, wait_until="domcontentloaded")
        await asyncio.sleep(random.uniform(8.0, 13.0))

        # 1. Solve slider first (slider takes precedence)
        slider_data = await self.extract_slider_data()
        if slider_data:
            success = await self.execute_drag_from_backend(slider_data)
            if success:
                print("[+] Slider solved! Moving to login form...")
            else:
                print("[-] Slider solve failed")
        else:
            print("[-] No slider appeared")

        # 2. Fill email and password after slider
        await asyncio.sleep(random.uniform(3.0, 6.0))
        await self.fill_login_form(email, password)

        await asyncio.sleep(10)
        await self.page.screenshot(path="final_state.png")
        await self.close()


if __name__ == "__main__":
    EMAIL = "blueeagle000018@outlook.com"
    PASSWORD = "blueBLUE1234!@#$"
    
    print("=== TIDAL DataDome Solver - v26 (Slider First + Precise Continue Button) ===")
    client = TidalDataDomeClient()
    asyncio.run(client.perform_login(EMAIL, PASSWORD))