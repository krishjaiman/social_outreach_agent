from abc import ABC, abstractmethod
from typing import List, Dict

class BaseScraper(ABC):
    @abstractmethod
    async def scrape(self, keywords: List[str], max_posts: int) -> List[Dict]:
        """
        Scrape posts matching keywords.
        Returns a list of dictionaries with keys: url, author, content, platform.
        """
        pass
