import streamlit as st
import sys
import os
import asyncio

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from db.session import get_db, init_db
from db.models import Draft, Post, StatusEnum
from poster.agent import post_comment
from main import run_pipeline

st.set_page_config(page_title="AI Outreach Dashboard", layout="wide")

# Ensure database tables exist before querying
init_db()

# --- SIDEBAR: Configuration & Pipeline ---
with st.sidebar:
    st.header("⚙️ Configuration")
    keywords_input = st.text_input("Target Keywords (comma-separated)", value="AI education, EdTech")
    st.caption("These keywords determine what posts the AI will look for.")
    
    st.divider()
    
    st.header("🚀 Run Pipeline")
    if st.button("Trigger Scraper & AI Agent", type="primary", use_container_width=True):
        keywords = [k.strip() for k in keywords_input.split(",") if k.strip()]
        if not keywords:
            st.error("Please enter at least one keyword.")
        else:
            with st.spinner(f"Running pipeline for: {', '.join(keywords)}...\nCheck terminal for logs."):
                asyncio.run(run_pipeline(keywords))
            st.success("Pipeline completed! New drafts added.")
            # We don't necessarily need st.rerun() here as state updates will trigger re-render of drafts below

st.title("Social Media Outreach Agent")

tab1, tab2 = st.tabs(["📝 Review Drafts", "📊 Metrics Dashboard"])

db = next(get_db())

# --- TAB 1: Review Drafts ---
with tab1:
    st.header("Pending Approvals")
    pending_drafts = db.query(Draft).filter(Draft.status == StatusEnum.PENDING).all()
    
    if not pending_drafts:
        st.info("No pending comments to review! Run the pipeline from the sidebar to find new posts.")
    else:
        for draft in pending_drafts:
            with st.container():
                st.markdown(f"### {draft.post.platform.value.capitalize()} Post by {draft.post.author}")
                st.markdown(f"**URL:** [{draft.post.url}]({draft.post.url})")
                
                with st.expander("Original Post Content"):
                    st.write(draft.post.content)
                
                edited_comment = st.text_area("Draft Comment", value=draft.comment_text, key=f"text_{draft.id}")
                
                col1, col2 = st.columns([1, 1])
                with col1:
                    if st.button("Approve & Post", key=f"approve_{draft.id}"):
                        draft.comment_text = edited_comment
                        draft.status = StatusEnum.APPROVED
                        db.commit()
                        
                        st.toast(f"Draft {draft.id} approved. Triggering Poster...")
                        
                        try:
                            success = asyncio.run(post_comment(draft.post.platform.value, draft.post.url, edited_comment))
                            if success:
                                draft.status = StatusEnum.POSTED
                                db.commit()
                                st.success(f"Successfully posted comment on {draft.post.platform.value}!")
                            else:
                                st.error(f"Failed to post comment. Check logs.")
                        except Exception as e:
                            st.error(f"Error during posting: {e}")
                        
                        st.rerun()
                        
                with col2:
                    if st.button("Reject", key=f"reject_{draft.id}"):
                        draft.status = StatusEnum.REJECTED
                        db.commit()
                        st.toast(f"Draft {draft.id} rejected.")
                        st.rerun()
                st.divider()

# --- TAB 2: Metrics Dashboard ---
with tab2:
    st.header("Performance Metrics")
    
    # Calculate metrics
    total_posts = db.query(Post).count()
    total_drafts = db.query(Draft).count()
    
    approved_count = db.query(Draft).filter(Draft.status == StatusEnum.APPROVED).count()
    posted_count = db.query(Draft).filter(Draft.status == StatusEnum.POSTED).count()
    rejected_count = db.query(Draft).filter(Draft.status == StatusEnum.REJECTED).count()
    
    successful_outreach = approved_count + posted_count
    total_reviewed = successful_outreach + rejected_count
    
    approval_rate = (successful_outreach / total_reviewed * 100) if total_reviewed > 0 else 0
    time_saved_mins = successful_outreach * 5 # Assume 5 mins saved per post
    
    # Display metrics in columns
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Posts Analyzed", total_posts)
    col2.metric("Total Drafts Generated", total_drafts)
    col3.metric("Successful Posts (Approved)", successful_outreach)
    col4.metric("Approval Rate", f"{approval_rate:.1f}%")
    
    st.divider()
    
    st.subheader("ROI / Impact")
    st.metric("Estimated Time Saved", f"{time_saved_mins} mins", help="Assuming 5 minutes saved per successful automated comment.")
