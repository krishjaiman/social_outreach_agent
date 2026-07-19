import google.generativeai as genai
import sys
import os
from pydantic import BaseModel, Field
import json

# Add the parent directory to sys.path to allow imports from config
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

if config.GEMINI_API_KEY:
    genai.configure(api_key=config.GEMINI_API_KEY)

# Use Gemini 1.5 Flash as requested
model = genai.GenerativeModel('gemini-1.5-flash')

class AnalysisResult(BaseModel):
    is_relevant: bool = Field(description="True if the post is relevant to the keywords and suitable for a comment.")
    draft_comment: str = Field(description="An insightful, non-promotional comment draft. Empty if not relevant.")
    reason: str = Field(description="Reason for relevance or irrelevance.")

def analyze_post(post_content: str, keywords: list[str]) -> AnalysisResult:
    prompt = f"""
    You are an AI Engineer acting as a professional, insightful social media outreach agent.
    Your goal is to review a social media post and determine if it is relevant to the following keywords: {', '.join(keywords)}.
    
    If the post is relevant and suitable for engagement:
    1. Set is_relevant to True.
    2. Draft a thoughtful, insightful, non-promotional comment (max 3 sentences) that adds value to the discussion.
    3. Provide a brief reason.
    
    If the post is NOT relevant, promotional spam, or inappropriate:
    1. Set is_relevant to False.
    2. Leave draft_comment empty.
    3. Provide a reason why it was skipped.
    
    Post Content:
    {post_content}
    """
    
    try:
        response = model.generate_content(
            prompt,
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=AnalysisResult,
            )
        )
        data = json.loads(response.text)
        return AnalysisResult(**data)
    except Exception as e:
        print(f"Error parsing Gemini response: {e}")
        return AnalysisResult(is_relevant=False, draft_comment="", reason=f"Failed to process: {str(e)}")
