from .linkedin import LinkedInScraper
from .twitter import TwitterScraper
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config
from typing import List, Dict

async def run_all_scrapers(keywords: List[str], max_posts: int = config.MAX_POSTS_PER_SCRAPE) -> List[Dict]:
    all_results = []
    
    li_scraper = LinkedInScraper()
    li_results = await li_scraper.scrape(keywords, max_posts // 2)
    all_results.extend(li_results)
    
    tw_scraper = TwitterScraper()
    tw_results = await tw_scraper.scrape(keywords, max_posts // 2)
    all_results.extend(tw_results)
    
    return all_results
