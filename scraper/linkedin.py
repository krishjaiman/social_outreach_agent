from playwright.async_api import async_playwright
from .base import BaseScraper
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from typing import List, Dict

class LinkedInScraper(BaseScraper):
    async def scrape(self, keywords: List[str], max_posts: int) -> List[Dict]:
        results = []
        if not os.path.exists(config.LINKEDIN_AUTH_STATE):
            print("LinkedIn auth state not found. Please run auth_setup.py first.")
            return results
            
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(storage_state=config.LINKEDIN_AUTH_STATE)
            page = await context.new_page()
            
            for keyword in keywords:
                if len(results) >= max_posts:
                    break
                    
                search_url = f"https://www.linkedin.com/search/results/content/?keywords={keyword}"
                await page.goto(search_url)
                await page.wait_for_timeout(3000) # Wait for posts to load
                
                # Naive scraping strategy
                posts = await page.locator("div.update-components-text").all()
                authors = await page.locator("span.update-components-actor__name").all()
                
                for i in range(min(len(posts), max_posts - len(results))):
                    content = await posts[i].inner_text() if i < len(posts) else "No content"
                    author = await authors[i].inner_text() if i < len(authors) else "Unknown Author"
                    url = f"https://www.linkedin.com/feed/update/urn:li:activity:dummy_{hash(content)}"
                    
                    results.append({
                        "platform": "linkedin",
                        "url": url,
                        "author": author.strip(),
                        "content": content.strip()
                    })
                    
            await browser.close()
        return results
