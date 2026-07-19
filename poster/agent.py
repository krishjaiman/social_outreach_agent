import asyncio
from playwright.async_api import async_playwright
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from db.models import PlatformEnum

async def post_comment(platform: str, url: str, comment_text: str) -> bool:
    """
    Deterministic Playwright script that navigates to the URL and inserts the comment.
    """
    auth_state = config.LINKEDIN_AUTH_STATE if platform == PlatformEnum.LINKEDIN.value else config.TWITTER_AUTH_STATE
    
    if not os.path.exists(auth_state):
        print(f"{platform} auth state not found. Cannot post.")
        return False
        
    try:
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context(storage_state=auth_state)
            page = await context.new_page()
            
            await page.goto(url)
            await page.wait_for_timeout(5000) # Wait for page and comment box to load
            
            if platform == PlatformEnum.LINKEDIN.value:
                # Basic strategy: find the comment input area, click, type, submit
                comment_box = page.locator("div.ql-editor")
                if await comment_box.count() > 0:
                    await comment_box.first.click()
                    await comment_box.first.fill(comment_text)
                    await page.wait_for_timeout(1000)
                    submit_button = page.locator("button.comments-comment-box__submit-button--profile")
                    if await submit_button.count() > 0:
                        await submit_button.first.click()
                        await page.wait_for_timeout(3000)
                        await browser.close()
                        return True
            elif platform == PlatformEnum.TWITTER.value:
                # Twitter reply box
                reply_box = page.locator("div[data-testid='tweetTextarea_0']")
                if await reply_box.count() > 0:
                    await reply_box.first.click()
                    await reply_box.first.fill(comment_text)
                    await page.wait_for_timeout(1000)
                    reply_button = page.locator("div[data-testid='tweetButtonInline']")
                    if await reply_button.count() > 0:
                        await reply_button.first.click()
                        await page.wait_for_timeout(3000)
                        await browser.close()
                        return True
            
            print(f"Failed to find comment box for {platform} on {url}")
            await browser.close()
            return False
            
    except Exception as e:
        print(f"Error while posting: {e}")
        return False
