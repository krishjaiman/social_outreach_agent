import asyncio
import sys
import os

sys.path.append(os.path.abspath(os.path.dirname(__file__)))
from db.session import init_db, get_db
from db.models import Post, Draft, PlatformEnum
from scraper.runner import run_all_scrapers
from ai.analyzer import analyze_post
import config

async def run_pipeline(keywords: list[str]):
    print(f"Initializing Database for keywords: {keywords}...")
    init_db()
    
    print("Running Scrapers...")
    scraped_data = await run_all_scrapers(keywords)
    print(f"Scraped {len(scraped_data)} posts.")
    
    db = next(get_db())
    
    for item in scraped_data:
        # Check if URL already exists
        existing_post = db.query(Post).filter(Post.url == item["url"]).first()
        if existing_post:
            print(f"Post {item['url']} already processed. Skipping.")
            continue
            
        print(f"Analyzing post by {item['author']} on {item['platform']}...")
        analysis = analyze_post(item["content"], keywords)
        
        if analysis.is_relevant and analysis.draft_comment:
            print("Post is relevant! Saving draft...")
            
            platform_val = PlatformEnum.LINKEDIN if item["platform"].lower() == "linkedin" else PlatformEnum.TWITTER
            
            new_post = Post(
                platform=platform_val,
                url=item["url"],
                author=item["author"],
                content=item["content"]
            )
            db.add(new_post)
            db.flush()
            
            new_draft = Draft(
                post_id=new_post.id,
                comment_text=analysis.draft_comment
            )
            db.add(new_draft)
            db.commit()
        else:
            print(f"Post not relevant. Reason: {analysis.reason}")
            
    print("Pipeline complete. Open Streamlit to review pending drafts.")

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Social Media Outreach Agent")
    parser.add_argument("--pipeline", action="store_true", help="Run the scraping and drafting pipeline")
    
    args = parser.parse_args()
    
    if args.pipeline:
        default_keywords = ["AI education", "EdTech India"]
        print(f"Running pipeline from CLI with default keywords: {default_keywords}")
        asyncio.run(run_pipeline(default_keywords))
    else:
        parser.print_help()
