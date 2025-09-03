"""
Session state management utilities for Streamlit.
"""
import streamlit as st
from typing import Any, Dict, List, Optional
from datetime import datetime
import uuid

from src.shared.schemas import Todo, ChatResponse


def initialize_session_state():
    """Initialize all session state variables"""
    
    # Chat state
    if "chat_session_id" not in st.session_state:
        st.session_state.chat_session_id = str(uuid.uuid4())
    
    if "chat_messages" not in st.session_state:
        st.session_state.chat_messages = []
    
    if "pending_todo" not in st.session_state:
        st.session_state.pending_todo = None
    
    if "pending_confirmation" not in st.session_state:
        st.session_state.pending_confirmation = False
    
    # Todo list state
    if "todos" not in st.session_state:
        st.session_state.todos = []
    
    if "selected_todo_id" not in st.session_state:
        st.session_state.selected_todo_id = None
    
    if "todo_filter" not in st.session_state:
        st.session_state.todo_filter = {
            "completed": None,
            "priority": None,
            "search": ""
        }
    
    # UI state
    if "show_stats" not in st.session_state:
        st.session_state.show_stats = False
    
    if "show_chat_history" not in st.session_state:
        st.session_state.show_chat_history = False
    
    if "current_page" not in st.session_state:
        st.session_state.current_page = "chat"
    
    # API state
    if "api_connected" not in st.session_state:
        st.session_state.api_connected = False
    
    if "last_error" not in st.session_state:
        st.session_state.last_error = None


def add_chat_message(message: str, is_user: bool = True, metadata: Optional[Dict] = None):
    """Add a message to the chat history"""
    chat_message = {
        "message": message,
        "is_user": is_user,
        "timestamp": datetime.now(),
        "metadata": metadata or {}
    }
    
    st.session_state.chat_messages.append(chat_message)


def set_pending_todo(chat_response: ChatResponse):
    """Set a todo as pending confirmation"""
    st.session_state.pending_todo = chat_response.extracted_todo
    st.session_state.pending_confirmation = chat_response.requires_confirmation


def clear_pending_todo():
    """Clear the pending todo confirmation"""
    st.session_state.pending_todo = None
    st.session_state.pending_confirmation = False


def update_todos(todos: List[Todo]):
    """Update the todos list in session state"""
    st.session_state.todos = todos


def add_todo(todo: Todo):
    """Add a new todo to the session state"""
    st.session_state.todos.append(todo)


def update_todo(updated_todo: Todo):
    """Update an existing todo in session state"""
    for i, todo in enumerate(st.session_state.todos):
        if todo.id == updated_todo.id:
            st.session_state.todos[i] = updated_todo
            break


def remove_todo(todo_id: int):
    """Remove a todo from session state"""
    st.session_state.todos = [
        todo for todo in st.session_state.todos 
        if todo.id != todo_id
    ]


def set_todo_filter(completed: Optional[bool] = None, priority: Optional[str] = None, search: str = ""):
    """Update todo filter settings"""
    st.session_state.todo_filter = {
        "completed": completed,
        "priority": priority,
        "search": search
    }


def get_filtered_todos() -> List[Todo]:
    """Get todos filtered by current filter settings"""
    todos = st.session_state.todos
    filter_settings = st.session_state.todo_filter
    
    # Apply filters
    if filter_settings["completed"] is not None:
        todos = [todo for todo in todos if todo.completed == filter_settings["completed"]]
    
    if filter_settings["priority"]:
        todos = [todo for todo in todos if todo.priority.value == int(filter_settings["priority"])]
    
    if filter_settings["search"]:
        search_term = filter_settings["search"].lower()
        todos = [
            todo for todo in todos 
            if search_term in todo.title.lower() or 
               (todo.description and search_term in todo.description.lower())
        ]
    
    return todos


def reset_chat_session():
    """Reset the current chat session"""
    st.session_state.chat_session_id = str(uuid.uuid4())
    st.session_state.chat_messages = []
    clear_pending_todo()


def set_error(error_message: str):
    """Set an error message"""
    st.session_state.last_error = {
        "message": error_message,
        "timestamp": datetime.now()
    }


def clear_error():
    """Clear the current error"""
    st.session_state.last_error = None


def get_error() -> Optional[Dict]:
    """Get the current error if any"""
    return st.session_state.last_error


def set_api_connected(connected: bool):
    """Set API connection status"""
    st.session_state.api_connected = connected


def is_api_connected() -> bool:
    """Check if API is connected"""
    return st.session_state.api_connected


def set_current_page(page: str):
    """Set the current page"""
    st.session_state.current_page = page


def get_current_page() -> str:
    """Get the current page"""
    return st.session_state.current_page


def get_session_summary() -> Dict[str, Any]:
    """Get a summary of the current session"""
    return {
        "session_id": st.session_state.chat_session_id,
        "total_messages": len(st.session_state.chat_messages),
        "user_messages": len([msg for msg in st.session_state.chat_messages if msg["is_user"]]),
        "ai_messages": len([msg for msg in st.session_state.chat_messages if not msg["is_user"]]),
        "total_todos": len(st.session_state.todos),
        "completed_todos": len([todo for todo in st.session_state.todos if todo.completed]),
        "pending_todos": len([todo for todo in st.session_state.todos if not todo.completed]),
        "has_pending_confirmation": st.session_state.pending_confirmation,
        "api_connected": st.session_state.api_connected,
        "current_page": st.session_state.current_page
    }
