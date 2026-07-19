from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum
from sqlalchemy.orm import declarative_base, relationship
from datetime import datetime
import enum

Base = declarative_base()

class PlatformEnum(enum.Enum):
    LINKEDIN = "linkedin"
    TWITTER = "twitter"

class StatusEnum(enum.Enum):
    PENDING = "pending"
    APPROVED = "approved"
    POSTED = "posted"
    REJECTED = "rejected"

class Post(Base):
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    platform = Column(Enum(PlatformEnum), nullable=False)
    url = Column(String, unique=True, index=True, nullable=False)
    author = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    scraped_at = Column(DateTime, default=datetime.utcnow)
    
    draft = relationship("Draft", back_populates="post", uselist=False, cascade="all, delete-orphan")

class Draft(Base):
    __tablename__ = "drafts"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False, unique=True)
    comment_text = Column(Text, nullable=False)
    status = Column(Enum(StatusEnum), default=StatusEnum.PENDING, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    post = relationship("Post", back_populates="draft")
