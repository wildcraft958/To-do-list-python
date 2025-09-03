"""
Chat service layer for managing conversations and AI interactions.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from datetime import datetime

from ..models.database import ChatSessionModel
from ...shared.schemas import ChatMessage


class ChatService:
    """Service class for chat-related business logic"""

    def __init__(self, db: Session):
        self.db = db

    def save_chat_message(
        self,
        session_id: str,
        user_message: str,
        ai_response: str,
        created_todo_id: Optional[int] = None
    ) -> ChatMessage:
        """Save a chat message to the database"""
        db_chat = ChatSessionModel(
            session_id=session_id,
            user_message=user_message,
            ai_response=ai_response,
            created_todo_id=created_todo_id
        )
        
        self.db.add(db_chat)
        self.db.commit()
        self.db.refresh(db_chat)
        
        return ChatMessage.model_validate(db_chat)

    def get_chat_history(
        self,
        session_id: str,
        limit: int = 50
    ) -> List[ChatMessage]:
        """Get chat history for a session"""
        db_messages = self.db.query(ChatSessionModel).filter(
            ChatSessionModel.session_id == session_id
        ).order_by(
            ChatSessionModel.timestamp.desc()
        ).limit(limit).all()
        
        # Reverse to get chronological order
        db_messages.reverse()
        
        return [ChatMessage.model_validate(msg) for msg in db_messages]

    def get_recent_sessions(self, limit: int = 10) -> List[str]:
        """Get list of recent session IDs"""
        sessions = self.db.query(ChatSessionModel.session_id).distinct().order_by(
            ChatSessionModel.timestamp.desc()
        ).limit(limit).all()
        
        return [session[0] for session in sessions]

    def delete_session(self, session_id: str) -> bool:
        """Delete all messages for a session"""
        deleted_count = self.db.query(ChatSessionModel).filter(
            ChatSessionModel.session_id == session_id
        ).delete()
        
        self.db.commit()
        return deleted_count > 0

    def get_session_stats(self, session_id: str) -> dict:
        """Get statistics for a chat session"""
        messages = self.db.query(ChatSessionModel).filter(
            ChatSessionModel.session_id == session_id
        ).all()
        
        todos_created = sum(1 for msg in messages if msg.created_todo_id is not None)
        
        return {
            "total_messages": len(messages),
            "todos_created": todos_created,
            "session_duration": self._calculate_session_duration(messages)
        }

    def _calculate_session_duration(self, messages: List[ChatSessionModel]) -> Optional[str]:
        """Calculate the duration of a chat session"""
        if len(messages) < 2:
            return None
        
        start_time = min(msg.timestamp for msg in messages)
        end_time = max(msg.timestamp for msg in messages)
        
        duration = end_time - start_time
        
        if duration.days > 0:
            return f"{duration.days} days, {duration.seconds // 3600} hours"
        elif duration.seconds > 3600:
            return f"{duration.seconds // 3600} hours, {(duration.seconds % 3600) // 60} minutes"
        else:
            return f"{duration.seconds // 60} minutes"
