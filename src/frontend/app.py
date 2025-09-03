"""
Main Streamlit application for the Natural Language Todo List.
"""
import streamlit as st
import os
from datetime import datetime

from src.frontend.utils import (
    initialize_session_state, get_api_client, set_api_connected, 
    is_api_connected, set_current_page, get_current_page, set_error,
    get_session_summary
)
from src.frontend.components import (
    render_chat_interface, render_chat_sidebar,
    render_todo_list, render_todo_sidebar,
    render_dashboard, render_dashboard_sidebar
)


def configure_page():
    """Configure Streamlit page settings"""
    st.set_page_config(
        page_title="Natural Language Todo List",
        page_icon="📝",
        layout="wide",
        initial_sidebar_state="expanded",
        menu_items={
            "Get Help": "https://github.com/wildcraft958/To-do-list-python",
            "Report a bug": "https://github.com/wildcraft958/To-do-list-python/issues",
            "About": """
            # Natural Language Todo List
            
            A sophisticated todo list application that enables users to create and manage tasks 
            through natural language conversation using LangChain and OpenRouter integration.
            
            **Features:**
            - Natural language task creation
            - AI-powered task extraction
            - Interactive chat interface
            - Comprehensive task management
            - Real-time statistics
            
            Built with ❤️ using Streamlit, FastAPI, and LangChain.
            """
        }
    )


def check_api_connection():
    """Check if the API backend is available"""
    try:
        api_client = get_api_client()
        health = api_client.health_check()
        set_api_connected(True)
        return True
    except Exception as e:
        set_api_connected(False)
        set_error(f"Cannot connect to API backend: {str(e)}")
        return False


def render_header():
    """Render the main application header"""
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.title("📝 Natural Language Todo List")
        st.caption("Create and manage tasks through conversation")
    
    with col2:
        # API status indicator
        if is_api_connected():
            st.success("🟢 API Connected")
        else:
            st.error("🔴 API Disconnected")
    
    with col3:
        # Current session info
        session_summary = get_session_summary()
        st.info(f"Session: {session_summary['session_id'][:8]}...")


def render_navigation():
    """Render the main navigation"""
    st.sidebar.title("📝 Todo Assistant")
    
    # Navigation buttons
    pages = {
        "💬 Chat": "chat",
        "📋 Todo List": "todos",
        "📊 Dashboard": "dashboard"
    }
    
    current_page = get_current_page()
    
    for label, page_key in pages.items():
        if st.sidebar.button(
            label, 
            use_container_width=True,
            type="primary" if current_page == page_key else "secondary"
        ):
            set_current_page(page_key)
            st.rerun()
    
    st.sidebar.divider()


def render_main_content():
    """Render the main content area based on current page"""
    current_page = get_current_page()
    
    # Check API connection before rendering content
    if not is_api_connected():
        if not check_api_connection():
            render_connection_error()
            return
    
    # Render page content
    if current_page == "chat":
        render_chat_interface()
    elif current_page == "todos":
        render_todo_list()
    elif current_page == "dashboard":
        render_dashboard()
    else:
        st.error(f"Unknown page: {current_page}")


def render_sidebar_content():
    """Render sidebar content based on current page"""
    current_page = get_current_page()
    
    if current_page == "chat":
        render_chat_sidebar()
    elif current_page == "todos":
        render_todo_sidebar()
    elif current_page == "dashboard":
        render_dashboard_sidebar()
    
    # Common sidebar elements
    render_common_sidebar()


def render_common_sidebar():
    """Render common sidebar elements"""
    st.sidebar.divider()
    
    # Session information
    with st.sidebar.expander("ℹ️ Session Info"):
        summary = get_session_summary()
        
        st.write(f"**Session ID:** {summary['session_id'][:8]}...")
        st.write(f"**Current Page:** {summary['current_page'].title()}")
        st.write(f"**API Connected:** {'✅' if summary['api_connected'] else '❌'}")
        st.write(f"**Total Messages:** {summary['total_messages']}")
        st.write(f"**Total Todos:** {summary['total_todos']}")
        
        if summary['has_pending_confirmation']:
            st.warning("⏳ Pending todo confirmation")
    
    # Settings
    with st.sidebar.expander("⚙️ Settings"):
        # API base URL
        api_url = st.text_input(
            "API Base URL",
            value=os.getenv("API_BASE_URL", "http://localhost:8000"),
            help="Backend API URL"
        )
        
        if st.button("🔄 Reconnect to API"):
            # Update API client with new URL
            if api_url:
                os.environ["API_BASE_URL"] = api_url
                st.cache_resource.clear()  # Clear cached API client
                check_api_connection()
                st.rerun()
        
        # Theme settings
        st.write("**Theme:** System Default")
        
        # Debug mode
        debug_mode = st.checkbox("Debug Mode", value=False)
        if debug_mode:
            st.json(get_session_summary())
    
    # Help
    with st.sidebar.expander("❓ Help"):
        st.write("**Getting Started:**")
        st.write("1. Go to Chat tab")
        st.write("2. Type natural language requests")
        st.write("3. Confirm extracted todos")
        st.write("4. Manage tasks in Todo List tab")
        
        st.write("**Example Requests:**")
        st.code("Add a reminder to call John tomorrow at 3 PM")
        st.code("Create a high priority task to submit report")
        st.code("Remind me to buy groceries this evening")


def render_connection_error():
    """Render connection error page"""
    st.error("🔴 Cannot Connect to Backend API")
    
    st.write("""
    The frontend cannot connect to the backend API. Please ensure:
    
    1. **Backend is running**: Start the FastAPI backend server
    2. **Correct URL**: Check the API base URL in settings
    3. **Network access**: Ensure there are no firewall issues
    """)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.code("""
# Start the backend server
cd src/backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
        """)
    
    with col2:
        if st.button("🔄 Retry Connection", type="primary"):
            check_api_connection()
            st.rerun()
    
    # API settings
    st.subheader("API Configuration")
    current_url = os.getenv("API_BASE_URL", "http://localhost:8000")
    new_url = st.text_input("API Base URL", value=current_url)
    
    if st.button("Update API URL"):
        os.environ["API_BASE_URL"] = new_url
        st.cache_resource.clear()
        st.success(f"API URL updated to: {new_url}")
        st.rerun()


def render_footer():
    """Render the application footer"""
    st.divider()
    
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.caption(
            "Natural Language Todo List | "
            f"Built with ❤️ using Streamlit & FastAPI | "
            f"Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        )


def main():
    """Main application entry point"""
    # Configure page
    configure_page()
    
    # Initialize session state
    initialize_session_state()
    
    # Check API connection on startup
    check_api_connection()
    
    # Render header
    render_header()
    
    # Render navigation
    render_navigation()
    
    # Render main content
    render_main_content()
    
    # Render sidebar content
    render_sidebar_content()
    
    # Render footer
    render_footer()


if __name__ == "__main__":
    main()
