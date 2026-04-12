from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import relationship
from app.database import Base

from pgvector.sqlalchemy import Vector
from passlib.context import CryptContext



# USER


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    papers = relationship("Paper", back_populates="owner", cascade="all, delete")
    projects = relationship("Project", back_populates="owner", cascade="all, delete")



# PROJECT (NEW)


class Project(Base):
    __tablename__ = "projects"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text, nullable=True)

    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    # Relationships
    owner = relationship("User", back_populates="projects")
    papers = relationship("Paper", back_populates="project", cascade="all, delete")



# PAPER


class Paper(Base):
    __tablename__ = "papers"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    authors = Column(String)
    year = Column(Integer)
    raw_text = Column(Text)

    # Multi-tenant isolation
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), index=True)

    # NEW: Project binding
    project_id = Column(Integer, ForeignKey("projects.id", ondelete="CASCADE"), nullable=True, index=True)

    # Optional global embedding
    embedding = Column(Vector(384))

    # Relationships
    owner = relationship("User", back_populates="papers")
    project = relationship("Project", back_populates="papers")
    chunks = relationship("PaperChunk", back_populates="paper", cascade="all, delete")
    extractions = relationship("ExtractedData", back_populates="paper", cascade="all, delete")



# PAPER CHUNK


class PaperChunk(Base):
    __tablename__ = "paper_chunks"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id", ondelete="CASCADE"))
    chunk_index = Column(Integer, nullable=False)
    chunk_text = Column(Text, nullable=False)
    embedding = Column(Vector(384), nullable=False)

    page_start = Column(Integer, nullable=True)
    page_end = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    paper = relationship("Paper", back_populates="chunks")



# EXTRACTED DATA


class ExtractedData(Base):
    __tablename__ = "extracted_data"

    id = Column(Integer, primary_key=True, index=True)
    paper_id = Column(Integer, ForeignKey("papers.id", ondelete="CASCADE"))

    hypothesis = Column(Text, nullable=True)
    method_technique = Column(Text, nullable=True)
    method_model = Column(Text, nullable=True)
    sample_size = Column(Text, nullable=True)
    finding = Column(Text, nullable=True)
    conclusion = Column(Text, nullable=True)

    json_data = Column(JSONB)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    paper = relationship("Paper", back_populates="extractions")


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")