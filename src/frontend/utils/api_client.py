"""
API client utilities for communicating with the FastAPI backend.
"""
import requests
import streamlit as st
from typing import List, Optional, Dict, Any
from datetime import datetime

from src.shared.schemas import (
    Todo, TodoCreate, TodoUpdate, ChatRequest, ChatResponse, 
    TodoConfirmation, Priority
)


class APIClient:
    """Client for communicating with the FastAPI backend"""
    
    def __init__(self, base_url: str = "http://localhost:8000"):
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/json"
        })
    
    def _handle_response(self, response: requests.Response) -> Dict[str, Any]:
        """Handle API response and raise exceptions for errors"""
        try:
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if response.status_code == 422:
                # Validation error
                error_detail = response.json().get("detail", "Validation error")
                raise ValueError(f"Validation error: {error_detail}")
            elif response.status_code == 404:
                raise ValueError("Resource not found")
            elif response.status_code >= 500:
                raise RuntimeError("Server error")
            else:
                raise ValueError(f"API error: {e}")
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f"Connection error: {e}")
    
    # Todo endpoints
    def get_todos(
        self,
        skip: int = 0,
        limit: int = 100,
        completed: Optional[bool] = None,
        priority: Optional[Priority] = None,
        search: Optional[str] = None
    ) -> List[Todo]:
        """Get todos with optional filtering"""
        params = {"skip": skip, "limit": limit}
        
        if completed is not None:
            params["completed"] = completed
        if priority is not None:
            params["priority"] = priority.value
        if search:
            params["search"] = search
        
        response = self.session.get(f"{self.base_url}/api/todos/", params=params)
        data = self._handle_response(response)
        
        return [Todo(**todo) for todo in data["data"]]
    
    def get_todo(self, todo_id: int) -> Todo:
        """Get a specific todo by ID"""
        response = self.session.get(f"{self.base_url}/api/todos/{todo_id}")
        data = self._handle_response(response)
        
        return Todo(**data["data"])
    
    def create_todo(self, todo_data: TodoCreate) -> Todo:
        """Create a new todo"""
        response = self.session.post(
            f"{self.base_url}/api/todos/",
            json=todo_data.model_dump(mode='json')
        )
        data = self._handle_response(response)
        
        return Todo(**data["data"])
    
    def update_todo(self, todo_id: int, todo_update: TodoUpdate) -> Todo:
        """Update an existing todo"""
        response = self.session.put(
            f"{self.base_url}/api/todos/{todo_id}",
            json=todo_update.model_dump(exclude_unset=True, mode='json')
        )
        data = self._handle_response(response)
        
        return Todo(**data["data"])
    
    def delete_todo(self, todo_id: int) -> bool:
        """Delete a todo"""
        response = self.session.delete(f"{self.base_url}/api/todos/{todo_id}")
        self._handle_response(response)
        return True
    
    def toggle_todo_completion(self, todo_id: int) -> Todo:
        """Toggle todo completion status"""
        response = self.session.patch(f"{self.base_url}/api/todos/{todo_id}/toggle")
        data = self._handle_response(response)
        
        return Todo(**data["data"])
    
    # Chat endpoints
    def send_chat_message(self, message: str, session_id: Optional[str] = None) -> ChatResponse:
        """Send a chat message and get AI response"""
        request_data = ChatRequest(message=message, session_id=session_id)
        
        response = self.session.post(
            f"{self.base_url}/api/chat/message",
            json=request_data.model_dump(mode='json')
        )
        data = self._handle_response(response)
        
        return ChatResponse(**data)
    
    def confirm_todo(self, confirmation: TodoConfirmation) -> Todo:
        """Confirm todo creation"""
        response = self.session.post(
            f"{self.base_url}/api/chat/confirm",
            json=confirmation.model_dump(mode='json')
        )
        data = self._handle_response(response)
        
        return Todo(**data["data"]) if data["data"] else None
    
    def get_chat_history(self, session_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Get chat history for a session"""
        response = self.session.get(
            f"{self.base_url}/api/chat/history/{session_id}",
            params={"limit": limit}
        )
        data = self._handle_response(response)
        
        return data["data"]["messages"]
    
    def get_recent_sessions(self, limit: int = 10) -> List[str]:
        """Get list of recent chat sessions"""
        response = self.session.get(
            f"{self.base_url}/api/chat/sessions/recent",
            params={"limit": limit}
        )
        data = self._handle_response(response)
        
        return data["data"]["sessions"]
    
    # Stats endpoints
    def get_todo_stats(self) -> Dict[str, Any]:
        """Get todo statistics"""
        response = self.session.get(f"{self.base_url}/api/todos/stats/overview")
        data = self._handle_response(response)
        
        return data["data"]
    
    def get_overdue_todos(self) -> List[Todo]:
        """Get overdue todos"""
        response = self.session.get(f"{self.base_url}/api/todos/overdue/list")
        data = self._handle_response(response)
        
        return [Todo(**todo) for todo in data["data"]]
    
    def get_upcoming_todos(self, hours: int = 24) -> List[Todo]:
        """Get upcoming todos"""
        response = self.session.get(f"{self.base_url}/api/todos/upcoming/{hours}")
        data = self._handle_response(response)
        
        return [Todo(**todo) for todo in data["data"]]
    
    def health_check(self) -> Dict[str, Any]:
        """Check API health"""
        response = self.session.get(f"{self.base_url}/health")
        return self._handle_response(response)


# Global API client instance
@st.cache_resource
def get_api_client() -> APIClient:
    """Get cached API client instance"""
    # Get API base URL from environment or default
    import os
    base_url = os.getenv("API_BASE_URL", "http://localhost:8000")
    return APIClient(base_url)
