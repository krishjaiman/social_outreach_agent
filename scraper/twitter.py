from playwright.async_api import async_playwright
from .base import BaseScraper
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from typing import List, Dict

class TwitterScraper(BaseScraper):
    async def scrape(self, keywords: List[str], max_posts: int) -> List[Dict]:
        results = []
        if not os.path.exists(config.TWITTER_AUTH_STATE):
            print("Twitter auth state not found. Please run auth_setup.py first.")
            return results
            
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(storage_state=config.TWITTER_AUTH_STATE)
            page = await context.new_page()
            
            for keyword in keywords:
                if len(results) >= max_posts:
                    break
                    
                search_url = f"https://twitter.com/search?q={keyword}&f=live"
                await page.goto(search_url)
                await page.wait_for_timeout(3000) # Wait for posts to load
                
                articles = await page.locator("article[data-testid='tweet']").all()
                
                for i in range(min(len(articles), max_posts - len(results))):
                    article = articles[i]
                    content_locator = article.locator("div[data-testid='tweetText']")
                    content = await content_locator.inner_text() if await content_locator.count() > 0 else ""
                    
                    author_locator = article.locator("div[data-testid='User-Name']")
                    author = await author_locator.inner_text() if await author_locator.count() > 0 else "Unknown"
                    author = author.split('\n')[0] if '\n' in author else author
                    
                    link_locator = article.locator("a[href*='/status/']")
                    url_path = await link_locator.first.get_attribute("href") if await link_locator.count() > 0 else f"/dummy/status/{hash(content)}"
                    url = f"https://twitter.com{url_path}"
                    
                    if content:
                        results.append({
                            "platform": "twitter",
                            "url": url,
                            "author": author.strip(),
                            "content": content.strip()
                        })
                    
            await browser.close()
        return results
