"""
Todo list display and management component.
"""
import streamlit as st
from typing import List, Optional
from datetime import datetime

from src.frontend.utils import (
    get_api_client, update_todos, update_todo, remove_todo,
    set_todo_filter, get_filtered_todos, set_error, clear_error, get_error
)
from src.shared.schemas import Todo, TodoUpdate, Priority


def render_todo_list():
    """Render the main todo list interface"""
    st.header("📋 Todo List")
    
    # Display any errors
    error = get_error()
    if error:
        st.error(f"Error: {error['message']}")
        if st.button("Clear Error"):
            clear_error()
            st.rerun()
    
    # Load todos from API
    load_todos()
    
    # Render filters
    render_todo_filters()
    
    # Render stats summary
    render_todo_stats()
    
    # Render todo list
    todos = get_filtered_todos()
    if todos:
        render_todos(todos)
    else:
        render_empty_state()


def load_todos():
    """Load todos from the API"""
    try:
        api_client = get_api_client()
        todos = api_client.get_todos()
        update_todos(todos)
    except Exception as e:
        set_error(f"Failed to load todos: {str(e)}")


def render_todo_filters():
    """Render todo filtering options"""
    with st.expander("🔍 Filters", expanded=False):
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            completed_filter = st.selectbox(
                "Status",
                options=[None, True, False],
                format_func=lambda x: "All" if x is None else ("Completed" if x else "Pending"),
                index=0
            )
        
        with col2:
            priority_filter = st.selectbox(
                "Priority",
                options=[None, "1", "2", "3", "4"],
                format_func=lambda x: "All" if x is None else {
                    "1": "Low", "2": "Medium", "3": "High", "4": "Urgent"
                }[x],
                index=0
            )
        
        with col3:
            search_filter = st.text_input("Search", placeholder="Search todos...")
        
        with col4:
            if st.button("Apply Filters"):
                set_todo_filter(
                    completed=completed_filter,
                    priority=priority_filter,
                    search=search_filter
                )
                st.rerun()


def render_todo_stats():
    """Render todo statistics"""
    todos = st.session_state.todos
    
    if not todos:
        return
    
    total = len(todos)
    completed = len([todo for todo in todos if todo.completed])
    pending = total - completed
    
    # Calculate overdue
    now = datetime.utcnow()
    overdue = len([
        todo for todo in todos 
        if todo.due_date and todo.due_date < now and not todo.completed
    ])
    
    # Display stats
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Total", total)
    
    with col2:
        st.metric("Completed", completed, delta=f"{(completed/total*100):.1f}%" if total > 0 else "0%")
    
    with col3:
        st.metric("Pending", pending)
    
    with col4:
        if overdue > 0:
            st.metric("Overdue", overdue, delta="⚠️")
        else:
            st.metric("Overdue", 0, delta="✅")


def render_todos(todos: List[Todo]):
    """Render the list of todos"""
    st.subheader(f"📝 Tasks ({len(todos)})")
    
    # Group todos by completion status
    pending_todos = [todo for todo in todos if not todo.completed]
    completed_todos = [todo for todo in todos if todo.completed]
    
    # Render pending todos first
    if pending_todos:
        st.write("**Pending Tasks**")
        for todo in pending_todos:
            render_todo_item(todo)
    
    # Render completed todos
    if completed_todos:
        with st.expander(f"✅ Completed Tasks ({len(completed_todos)})", expanded=False):
            for todo in completed_todos:
                render_todo_item(todo)


def render_todo_item(todo: Todo):
    """Render a single todo item"""
    # Create a container for the todo item
    container = st.container()
    
    with container:
        col1, col2, col3 = st.columns([0.1, 0.7, 0.2])
        
        # Completion checkbox
        with col1:
            completed = st.checkbox(
                "",
                value=todo.completed,
                key=f"todo_complete_{todo.id}",
                label_visibility="collapsed"
            )
            
            if completed != todo.completed:
                toggle_todo_completion(todo.id)
        
        # Todo content
        with col2:
            # Title with strikethrough if completed
            if todo.completed:
                st.markdown(f"~~**{todo.title}**~~")
            else:
                st.markdown(f"**{todo.title}**")
            
            # Description
            if todo.description:
                st.write(todo.description)
            
            # Metadata
            render_todo_metadata(todo)
        
        # Actions
        with col3:
            render_todo_actions(todo)


def render_todo_metadata(todo: Todo):
    """Render todo metadata (priority, due date, etc.)"""
    metadata_items = []
    
    # Priority
    priority_labels = {1: "🟢 Low", 2: "🟡 Medium", 3: "🟠 High", 4: "🔴 Urgent"}
    priority_label = priority_labels.get(todo.priority, "🟡 Medium")
    metadata_items.append(priority_label)
    
    # Due date
    if todo.due_date:
        now = datetime.utcnow()
        if todo.due_date < now and not todo.completed:
            # Overdue
            date_str = f"🚨 Due: {todo.due_date.strftime('%Y-%m-%d %H:%M')}"
        else:
            date_str = f"📅 Due: {todo.due_date.strftime('%Y-%m-%d %H:%M')}"
        metadata_items.append(date_str)
    
    # Created date
    created_str = f"📝 Created: {todo.created_at.strftime('%Y-%m-%d')}"
    metadata_items.append(created_str)
    
    # Display metadata
    st.caption(" | ".join(metadata_items))


def render_todo_actions(todo: Todo):
    """Render todo action buttons"""
    col1, col2 = st.columns(2)
    
    with col1:
        if st.button("✏️", key=f"edit_{todo.id}", help="Edit todo"):
            render_todo_edit_modal(todo)
    
    with col2:
        if st.button("🗑️", key=f"delete_{todo.id}", help="Delete todo"):
            delete_todo(todo.id)


def render_todo_edit_modal(todo: Todo):
    """Render todo edit modal"""
    st.session_state[f"edit_todo_{todo.id}"] = True


# def edit_todo_dialog(todo: Todo):
#     """Dialog for editing a todo"""
#     with st.form("edit_todo_form"):
#         title = st.text_input("Title", value=todo.title)
#         description = st.text_area("Description", value=todo.description or "")
#         
#         col1, col2 = st.columns(2)
#         
#         with col1:
#             priority = st.selectbox(
#                 "Priority",
#                 options=[1, 2, 3, 4],
#                 index=todo.priority - 1,
#                 format_func=lambda x: {1: "Low", 2: "Medium", 3: "High", 4: "Urgent"}[x]
#             )
#         
#         with col2:
#             due_date = st.datetime_input(
#                 "Due Date",
#                 value=todo.due_date if todo.due_date else None
#             )
#         
#         col1, col2 = st.columns(2)
#         
#         with col1:
#             if st.form_submit_button("💾 Save Changes", type="primary"):
#                 update_todo_item(todo.id, title, description, priority, due_date)
#                 st.rerun()
#         
#         with col2:
#             if st.form_submit_button("❌ Cancel"):
#                 st.rerun()


def update_todo_item(todo_id: int, title: str, description: str, priority: int, due_date):
    """Update a todo item"""
    try:
        api_client = get_api_client()
        
        todo_update = TodoUpdate(
            title=title if title else None,
            description=description if description else None,
            priority=Priority(priority),
            due_date=due_date if due_date else None
        )
        
        updated_todo = api_client.update_todo(todo_id, todo_update)
        update_todo(updated_todo)
        st.success("Todo updated successfully!")
        
    except Exception as e:
        set_error(f"Failed to update todo: {str(e)}")


def toggle_todo_completion(todo_id: int):
    """Toggle todo completion status"""
    try:
        api_client = get_api_client()
        updated_todo = api_client.toggle_todo_completion(todo_id)
        update_todo(updated_todo)
        
    except Exception as e:
        set_error(f"Failed to toggle todo completion: {str(e)}")


def delete_todo(todo_id: int):
    """Delete a todo"""
    if st.confirm("Are you sure you want to delete this todo?"):
        try:
            api_client = get_api_client()
            api_client.delete_todo(todo_id)
            remove_todo(todo_id)
            st.success("Todo deleted successfully!")
            
        except Exception as e:
            set_error(f"Failed to delete todo: {str(e)}")


def render_empty_state():
    """Render empty state when no todos are found"""
    st.info("📝 No todos found. Start by creating one through the chat interface!")
    
    if st.button("💬 Go to Chat"):
        from ..utils import set_current_page
        set_current_page("chat")
        st.rerun()


def render_todo_sidebar():
    """Render todo-related sidebar options"""
    st.sidebar.header("📋 Todo Options")
    
    # Quick stats
    todos = st.session_state.todos
    if todos:
        total = len(todos)
        completed = len([todo for todo in todos if todo.completed])
        pending = total - completed
        
        st.sidebar.metric("Total Tasks", total)
        st.sidebar.metric("Completed", completed)
        st.sidebar.metric("Pending", pending)
        
        # Progress bar
        if total > 0:
            progress = completed / total
            st.sidebar.progress(progress, text=f"Progress: {progress:.1%}")
    
    # Quick actions
    st.sidebar.subheader("Quick Actions")
    
    if st.sidebar.button("🔄 Refresh Todos"):
        load_todos()
        st.rerun()
    
    if st.sidebar.button("✅ Mark All Complete"):
        mark_all_complete()
    
    if st.sidebar.button("🔄 Mark All Pending"):
        mark_all_pending()


def mark_all_complete():
    """Mark all todos as completed"""
    # Implementation would batch update all todos
    st.sidebar.success("Feature coming soon!")


def mark_all_pending():
    """Mark all todos as pending"""
    # Implementation would batch update all todos
    st.sidebar.success("Feature coming soon!")
