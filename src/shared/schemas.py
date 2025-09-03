"""
Shared Pydantic models and schemas used across frontend and backend.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from enum import IntEnum


class Priority(IntEnum):
    """Todo priority levels"""
    LOW = 1
    MEDIUM = 2
    HIGH = 3
    URGENT = 4


class TodoBase(BaseModel):
    """Base todo model with common fields"""
    title: str = Field(..., min_length=1, max_length=200, description="Task title")
    description: Optional[str] = Field(None, max_length=1000, description="Task description")
    priority: Priority = Field(Priority.MEDIUM, description="Task priority (1-4)")
    due_date: Optional[datetime] = Field(None, description="Task due date")
    completed: bool = Field(False, description="Task completion status")


class TodoCreate(TodoBase):
    """Schema for creating a new todo"""
    pass


class TodoUpdate(BaseModel):
    """Schema for updating an existing todo"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    priority: Optional[Priority] = None
    due_date: Optional[datetime] = None
    completed: Optional[bool] = None


class Todo(TodoBase):
    """Complete todo model with database fields"""
    id: int = Field(..., description="Unique todo ID")
    created_at: datetime = Field(..., description="Creation timestamp")
    updated_at: datetime = Field(..., description="Last update timestamp")

    class Config:
        from_attributes = True


class ChatMessage(BaseModel):
    """Chat message model"""
    session_id: str = Field(..., description="Chat session ID")
    user_message: str = Field(..., min_length=1, description="User's message")
    ai_response: str = Field(..., description="AI's response")
    created_todo_id: Optional[int] = Field(None, description="ID of todo created from this message")
    timestamp: datetime = Field(default_factory=datetime.utcnow, description="Message timestamp")

    class Config:
        from_attributes = True


class ChatRequest(BaseModel):
    """Request model for chat endpoint"""
    message: str = Field(..., min_length=1, max_length=1000, description="User's natural language message")
    session_id: Optional[str] = Field(None, description="Optional session ID for conversation continuity")


class ChatResponse(BaseModel):
    """Response model for chat endpoint"""
    session_id: str = Field(..., description="Chat session ID")
    ai_response: str = Field(..., description="AI's response to the user")
    extracted_todo: Optional[TodoCreate] = Field(None, description="Extracted todo information")
    requires_confirmation: bool = Field(False, description="Whether the todo requires user confirmation")
    conversation_complete: bool = Field(False, description="Whether the conversation is complete")


class TodoConfirmation(BaseModel):
    """Model for confirming todo creation"""
    session_id: str = Field(..., description="Chat session ID")
    confirmed: bool = Field(..., description="Whether user confirms the todo creation")
    modified_todo: Optional[TodoCreate] = Field(None, description="Modified todo if user made changes")


class APIResponse(BaseModel):
    """Generic API response wrapper"""
    success: bool = Field(..., description="Whether the request was successful")
    message: str = Field(..., description="Response message")
    data: Optional[dict] = Field(None, description="Response data")


class TodoListResponse(APIResponse):
    """Response for todo list endpoint"""
    data: List[Todo]


class TodoResponse(APIResponse):
    """Response for single todo endpoint"""
    data: Optional[Todo] = None
