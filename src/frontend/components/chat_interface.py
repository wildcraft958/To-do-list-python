"""
Chat interface component for natural language todo creation.
"""
import streamlit as st
from typing import Optional
from datetime import datetime, time

from src.frontend.utils import (
    get_api_client, add_chat_message, set_pending_todo, clear_pending_todo,
    set_error, clear_error, get_error, add_todo
)
from src.shared.schemas import TodoConfirmation, TodoCreate, Priority


def render_chat_interface():
    """Render the main chat interface"""
    st.header("💬 Natural Language Todo Assistant")
    st.write("Tell me what you need to do, and I'll help you create a task!")
    
    # Display any errors
    error = get_error()
    if error:
        st.error(f"Error: {error['message']}")
        if st.button("Clear Error"):
            clear_error()
            st.rerun()
    
    # Display chat messages
    render_chat_messages()
    
    # Display pending todo confirmation if any
    if st.session_state.pending_confirmation:
        render_todo_confirmation()
    
    # Chat input
    render_chat_input()


def render_chat_messages():
    """Render the chat message history"""
    if not st.session_state.chat_messages:
        st.info("👋 Hi! I'm your todo assistant. You can say things like:")
        st.write("- 'Add a reminder to call John tomorrow at 3 PM'")
        st.write("- 'Create a high priority task to submit the report by Friday'")
        st.write("- 'Remind me to buy groceries this evening'")
        return
    
    # Create a container for messages
    chat_container = st.container()
    
    with chat_container:
        for message in st.session_state.chat_messages:
            if message["is_user"]:
                st.chat_message("user").write(message["message"])
            else:
                st.chat_message("assistant").write(message["message"])


def render_chat_input():
    """Render the chat input field"""
    # Disable input if waiting for confirmation
    disabled = st.session_state.pending_confirmation
    
    # Chat input
    if prompt := st.chat_input(
        "What would you like to add to your todo list?",
        disabled=disabled
    ):
        # Add user message to chat
        add_chat_message(prompt, is_user=True)
        
        # Display user message immediately
        st.chat_message("user").write(prompt)
        
        # Process the message
        process_chat_message(prompt)


def process_chat_message(message: str):
    """Process a chat message through the API"""
    try:
        api_client = get_api_client()
        
        # Send message to API
        with st.spinner("Processing your request..."):
            response = api_client.send_chat_message(
                message, 
                st.session_state.chat_session_id
            )
        
        # Add AI response to chat
        add_chat_message(response.ai_response, is_user=False)
        
        # Display AI response
        st.chat_message("assistant").write(response.ai_response)
        
        # Handle todo extraction
        if response.extracted_todo:
            set_pending_todo(response)
            st.rerun()
        
    except Exception as e:
        error_msg = f"Failed to process message: {str(e)}"
        set_error(error_msg)
        st.rerun()


def render_todo_confirmation():
    """Render todo confirmation interface"""
    if not st.session_state.pending_todo:
        return
    
    st.divider()
    st.subheader("🔍 Confirm Todo Details")
    
    todo = st.session_state.pending_todo
    
    # Create form for todo confirmation/editing
    with st.form("todo_confirmation"):
        col1, col2 = st.columns(2)
        
        with col1:
            title = st.text_input("Title", value=todo.title)
            description = st.text_area("Description", value=todo.description or "")
        
        with col2:
            priority = st.selectbox(
                "Priority",
                options=[1, 2, 3, 4],
                index=todo.priority - 1,
                format_func=lambda x: {1: "Low", 2: "Medium", 3: "High", 4: "Urgent"}[x]
            )
            
            due_date = st.date_input(
                "Due Date",
                value=todo.due_date.date() if todo.due_date else None,
                help="Leave empty for no due date"
            )
            
            # Convert date back to datetime for consistency
            if due_date:
                due_date = datetime.combine(due_date, time(23, 59))
        
        # Confirmation buttons
        col1, col2, col3 = st.columns(3)
        
        with col1:
            confirm_button = st.form_submit_button("✅ Create Todo", type="primary")
        
        with col2:
            cancel_button = st.form_submit_button("❌ Cancel")
        
        with col3:
            modify_button = st.form_submit_button("✏️ Modify & Create")
        
        # Handle form submission
        if confirm_button or modify_button:
            try:
                # Create todo data
                todo_data = TodoCreate(
                    title=title,
                    description=description if description else None,
                    priority=Priority(priority),
                    due_date=due_date if due_date else None,
                    completed=False
                )
                
                # Confirm todo creation
                confirmation = TodoConfirmation(
                    session_id=st.session_state.chat_session_id,
                    confirmed=True,
                    modified_todo=todo_data
                )
                
                api_client = get_api_client()
                created_todo = api_client.confirm_todo(confirmation)
                
                if created_todo:
                    # Add to local state
                    add_todo(created_todo)
                    
                    # Add success message to chat
                    success_msg = f"✅ Todo created successfully: '{created_todo.title}'"
                    add_chat_message(success_msg, is_user=False)
                    
                    st.success(success_msg)
                
                # Clear pending state
                clear_pending_todo()
                st.rerun()
                
            except Exception as e:
                error_msg = f"Failed to create todo: {str(e)}"
                set_error(error_msg)
                st.rerun()
        
        elif cancel_button:
            # Add cancellation message to chat
            cancel_msg = "Todo creation cancelled."
            add_chat_message(cancel_msg, is_user=False)
            
            # Clear pending state
            clear_pending_todo()
            st.rerun()


def render_chat_sidebar():
    """Render chat-related sidebar options"""
    st.sidebar.header("💬 Chat Options")
    
    # Session info
    with st.sidebar.expander("Session Info"):
        st.write(f"**Session ID:** {st.session_state.chat_session_id[:8]}...")
        st.write(f"**Messages:** {len(st.session_state.chat_messages)}")
        
        if st.session_state.pending_confirmation:
            st.warning("⏳ Waiting for todo confirmation")
    
    # Chat controls
    if st.sidebar.button("🔄 New Chat Session"):
        from ..utils import reset_chat_session
        reset_chat_session()
        st.rerun()
    
    # Chat history
    with st.sidebar.expander("Chat History"):
        if st.session_state.chat_messages:
            for i, msg in enumerate(st.session_state.chat_messages[-5:]):  # Show last 5
                icon = "👤" if msg["is_user"] else "🤖"
                timestamp = msg["timestamp"].strftime("%H:%M")
                preview = msg["message"][:30] + "..." if len(msg["message"]) > 30 else msg["message"]
                st.write(f"{icon} {timestamp}: {preview}")
        else:
            st.write("No messages yet")
    
    # Export chat
    if st.sidebar.button("💾 Export Chat"):
        export_chat_history()


def export_chat_history():
    """Export chat history as a downloadable file"""
    if not st.session_state.chat_messages:
        st.sidebar.warning("No chat history to export")
        return
    
    # Format chat history
    export_text = f"Chat History - Session {st.session_state.chat_session_id}\n"
    export_text += "=" * 50 + "\n\n"
    
    for msg in st.session_state.chat_messages:
        timestamp = msg["timestamp"].strftime("%Y-%m-%d %H:%M:%S")
        sender = "User" if msg["is_user"] else "Assistant"
        export_text += f"[{timestamp}] {sender}: {msg['message']}\n\n"
    
    # Provide download button
    st.sidebar.download_button(
        label="📥 Download Chat History",
        data=export_text,
        file_name=f"chat_history_{st.session_state.chat_session_id[:8]}.txt",
        mime="text/plain"
    )
