"""
Frontend utilities package initialization.
"""
from .api_client import APIClient, get_api_client
from .session_state import (
    initialize_session_state, add_chat_message, set_pending_todo,
    clear_pending_todo, update_todos, add_todo, update_todo, remove_todo,
    set_todo_filter, get_filtered_todos, reset_chat_session, set_error,
    clear_error, get_error, set_api_connected, is_api_connected,
    set_current_page, get_current_page, get_session_summary
)

__all__ = [
    "APIClient",
    "get_api_client",
    "initialize_session_state",
    "add_chat_message",
    "set_pending_todo",
    "clear_pending_todo", 
    "update_todos",
    "add_todo",
    "update_todo",
    "remove_todo",
    "set_todo_filter",
    "get_filtered_todos",
    "reset_chat_session",
    "set_error",
    "clear_error",
    "get_error",
    "set_api_connected",
    "is_api_connected",
    "set_current_page",
    "get_current_page",
    "get_session_summary"
]
