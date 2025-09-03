"""
Chat API endpoints for natural language processing.
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..models import get_db
from ..services import ChatService, TodoService
from ..utils.langchain_agent import get_todo_agent
from ...shared.schemas import (
    ChatRequest, ChatResponse, TodoConfirmation, APIResponse,
    TodoResponse, ChatMessage
)
from ...shared.utils import generate_session_id, format_todo_for_display
from ..utils.logging import get_logger, log_chat_interaction, log_todo_created

router = APIRouter(prefix="/api/chat", tags=["chat"])
logger = get_logger("chat_api")


@router.post("/message", response_model=ChatResponse)
async def process_chat_message(
    request: ChatRequest,
    db: Session = Depends(get_db)
):
    """Process a natural language message and extract todo information"""
    try:
        # Generate session ID if not provided
        session_id = request.session_id or generate_session_id()
        
        # Get the AI agent
        agent = get_todo_agent()
        
        # Process the message
        result = agent.process_message(request.message, session_id)
        
        # Save chat message to database
        chat_service = ChatService(db)
        chat_service.save_chat_message(
            session_id=session_id,
            user_message=request.message,
            ai_response=result["ai_response"]
        )
        
        # Log the interaction
        log_chat_interaction(
            session_id, 
            request.message, 
            len(result["ai_response"])
        )
        
        return ChatResponse(
            session_id=session_id,
            ai_response=result["ai_response"],
            extracted_todo=result["extracted_todo"],
            requires_confirmation=result["requires_confirmation"],
            conversation_complete=result["conversation_complete"]
        )
        
    except Exception as e:
        logger.error(f"Error processing chat message: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/confirm", response_model=TodoResponse)
async def confirm_todo_creation(
    confirmation: TodoConfirmation,
    db: Session = Depends(get_db)
):
    """Confirm and create a todo from extracted information"""
    try:
        # Use modified todo if provided, otherwise need to get from session
        if not confirmation.confirmed:
            return TodoResponse(
                success=False,
                message="Todo creation cancelled by user",
                data=None
            )
        
        if not confirmation.modified_todo:
            raise HTTPException(
                status_code=400, 
                detail="No todo data provided for confirmation"
            )
        
        # Create the todo
        todo_service = TodoService(db)
        todo = todo_service.create_todo(confirmation.modified_todo)
        
        # Update chat history with the created todo ID
        chat_service = ChatService(db)
        # Note: In a production app, you'd want to link this to the specific chat message
        
        # Log the todo creation
        log_todo_created(todo.id, todo.title, confirmation.session_id)
        
        # Send confirmation response through the agent
        agent = get_todo_agent()
        confirmation_message = f"Great! I've created your todo: {format_todo_for_display(todo.model_dump())}"
        
        # Save the confirmation message
        chat_service.save_chat_message(
            session_id=confirmation.session_id,
            user_message="[Confirmed todo creation]",
            ai_response=confirmation_message,
            created_todo_id=todo.id
        )
        
        return TodoResponse(
            success=True,
            message="Todo created successfully",
            data=todo
        )
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error confirming todo creation: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/history/{session_id}")
async def get_chat_history(
    session_id: str,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get chat history for a session"""
    try:
        chat_service = ChatService(db)
        messages = chat_service.get_chat_history(session_id, limit)
        
        return {
            "success": True,
            "message": f"Retrieved {len(messages)} messages",
            "data": {
                "session_id": session_id,
                "messages": messages
            }
        }
    except Exception as e:
        logger.error(f"Error getting chat history: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/sessions/recent")
async def get_recent_sessions(
    limit: int = 10,
    db: Session = Depends(get_db)
):
    """Get list of recent chat sessions"""
    try:
        chat_service = ChatService(db)
        sessions = chat_service.get_recent_sessions(limit)
        
        return {
            "success": True,
            "message": f"Retrieved {len(sessions)} recent sessions",
            "data": {"sessions": sessions}
        }
    except Exception as e:
        logger.error(f"Error getting recent sessions: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/sessions/{session_id}", response_model=APIResponse)
async def delete_chat_session(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Delete a chat session and all its messages"""
    try:
        chat_service = ChatService(db)
        success = chat_service.delete_session(session_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Session not found")
        
        return APIResponse(
            success=True,
            message="Chat session deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting chat session: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/sessions/{session_id}/stats")
async def get_session_stats(
    session_id: str,
    db: Session = Depends(get_db)
):
    """Get statistics for a chat session"""
    try:
        chat_service = ChatService(db)
        stats = chat_service.get_session_stats(session_id)
        
        return {
            "success": True,
            "message": "Session statistics retrieved successfully",
            "data": {
                "session_id": session_id,
                "stats": stats
            }
        }
    except Exception as e:
        logger.error(f"Error getting session stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/reset", response_model=APIResponse)
async def reset_conversation():
    """Reset the AI agent's conversation memory"""
    try:
        agent = get_todo_agent()
        agent.reset_conversation()
        
        return APIResponse(
            success=True,
            message="Conversation memory reset successfully"
        )
    except Exception as e:
        logger.error(f"Error resetting conversation: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
