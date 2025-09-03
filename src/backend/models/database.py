"""
SQLAlchemy database models for the todo application.
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

Base = declarative_base()


class TodoModel(Base):
    """SQLAlchemy model for todos table"""
    __tablename__ = "todos"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    title = Column(String(200), nullable=False, index=True)
    description = Column(Text, nullable=True)
    priority = Column(Integer, nullable=False, default=2)  # 1-4 scale
    due_date = Column(DateTime, nullable=True, index=True)
    completed = Column(Boolean, nullable=False, default=False, index=True)
    created_at = Column(DateTime, nullable=False, default=func.now(), index=True)
    updated_at = Column(DateTime, nullable=False, default=func.now(), onupdate=func.now())

    # Relationship to chat sessions
    chat_sessions = relationship("ChatSessionModel", back_populates="created_todo")

    def __repr__(self):
        return f"<Todo(id={self.id}, title='{self.title}', priority={self.priority})>"


class ChatSessionModel(Base):
    """SQLAlchemy model for chat_sessions table"""
    __tablename__ = "chat_sessions"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id = Column(String(36), nullable=False, index=True)  # UUID string
    user_message = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    created_todo_id = Column(Integer, ForeignKey("todos.id"), nullable=True, index=True)
    timestamp = Column(DateTime, nullable=False, default=func.now(), index=True)

    # Relationship to todos
    created_todo = relationship("TodoModel", back_populates="chat_sessions")

    def __repr__(self):
        return f"<ChatSession(id={self.id}, session_id='{self.session_id}', todo_id={self.created_todo_id})>"
