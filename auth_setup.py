import asyncio
from playwright.async_api import async_playwright
import config
import os

async def save_auth_state(platform: str, url: str, state_path: str):
    print(f"Opening browser for {platform} login...")
    print("Please log in manually.")
    
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)
        context = await browser.new_context()
        page = await context.new_page()
        
        await page.goto(url)
        
        print("Press Enter in this console after you have successfully logged in...")
        # Since input() blocks the async loop if not run properly, we'll use a threaded executor
        await asyncio.get_event_loop().run_in_executor(None, input)
        
        print(f"Saving state to {state_path}...")
        await context.storage_state(path=state_path)
        await browser.close()
        print("State saved successfully.")

async def main():
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("platform", choices=["linkedin", "twitter"], help="Platform to authenticate")
    args = parser.parse_args()
    
    if args.platform == "linkedin":
        await save_auth_state("LinkedIn", "https://www.linkedin.com/login", config.LINKEDIN_AUTH_STATE)
    elif args.platform == "twitter":
        await save_auth_state("Twitter", "https://twitter.com/login", config.TWITTER_AUTH_STATE)

if __name__ == "__main__":
    asyncio.run(main())
