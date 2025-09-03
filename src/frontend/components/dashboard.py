"""
Dashboard component for overview and statistics.
"""
import streamlit as st
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

from src.frontend.utils import get_api_client, set_error, get_error, clear_error


def render_dashboard():
    """Render the main dashboard"""
    st.header("📊 Dashboard")
    
    # Display any errors
    error = get_error()
    if error:
        st.error(f"Error: {error['message']}")
        if st.button("Clear Error"):
            clear_error()
            st.rerun()
    
    # Load dashboard data
    try:
        load_dashboard_data()
    except Exception as e:
        set_error(f"Failed to load dashboard data: {str(e)}")
        return
    
    # Render dashboard sections
    render_overview_metrics()
    render_priority_distribution()
    render_completion_trends()
    render_upcoming_and_overdue()


def load_dashboard_data():
    """Load all data needed for the dashboard"""
    api_client = get_api_client()
    
    # Load basic stats
    st.session_state.dashboard_stats = api_client.get_todo_stats()
    
    # Load all todos for detailed analysis
    st.session_state.dashboard_todos = api_client.get_todos(limit=1000)
    
    # Load overdue and upcoming
    st.session_state.overdue_todos = api_client.get_overdue_todos()
    st.session_state.upcoming_todos = api_client.get_upcoming_todos(24)


def render_overview_metrics():
    """Render overview metrics cards"""
    stats = st.session_state.dashboard_stats
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric(
            "Total Tasks",
            stats["total"],
            delta=None
        )
    
    with col2:
        completion_rate = (stats["completed"] / stats["total"] * 100) if stats["total"] > 0 else 0
        st.metric(
            "Completed",
            stats["completed"],
            delta=f"{completion_rate:.1f}%"
        )
    
    with col3:
        st.metric(
            "Pending",
            stats["pending"],
            delta=None
        )
    
    with col4:
        overdue_delta = f"⚠️ {stats['overdue']}" if stats["overdue"] > 0 else "✅ None"
        st.metric(
            "Overdue",
            stats["overdue"],
            delta=overdue_delta
        )


def render_priority_distribution():
    """Render priority distribution chart"""
    st.subheader("📈 Priority Distribution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # Priority pie chart
        priority_data = st.session_state.dashboard_stats["by_priority"]
        
        if any(priority_data.values()):
            labels = ["Low", "Medium", "High", "Urgent"]
            values = [
                priority_data.get("low", 0),
                priority_data.get("medium", 0),
                priority_data.get("high", 0),
                priority_data.get("urgent", 0)
            ]
            colors = ["#28a745", "#ffc107", "#fd7e14", "#dc3545"]
            
            fig = go.Figure(data=[go.Pie(
                labels=labels,
                values=values,
                marker_colors=colors,
                hole=0.3
            )])
            
            fig.update_layout(
                title="Tasks by Priority",
                showlegend=True,
                height=400
            )
            
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No pending tasks to display priority distribution")
    
    with col2:
        # Priority table
        st.write("**Priority Breakdown**")
        
        priority_df = pd.DataFrame([
            {"Priority": "🔴 Urgent", "Count": priority_data.get("urgent", 0)},
            {"Priority": "🟠 High", "Count": priority_data.get("high", 0)},
            {"Priority": "🟡 Medium", "Count": priority_data.get("medium", 0)},
            {"Priority": "🟢 Low", "Count": priority_data.get("low", 0)},
        ])
        
        st.dataframe(priority_df, hide_index=True, use_container_width=True)


def render_completion_trends():
    """Render completion trends over time"""
    st.subheader("📅 Completion Trends")
    
    todos = st.session_state.dashboard_todos
    
    if not todos:
        st.info("No todos available for trend analysis")
        return
    
    # Convert to DataFrame for analysis
    df_data = []
    for todo in todos:
        df_data.append({
            "created_date": todo.created_at.date(),
            "completed": todo.completed,
            "priority": todo.priority
        })
    
    df = pd.DataFrame(df_data)
    
    if df.empty:
        st.info("No data available for trend analysis")
        return
    
    # Group by date
    daily_stats = df.groupby("created_date").agg({
        "completed": ["count", "sum"]
    }).reset_index()
    
    daily_stats.columns = ["date", "total_created", "completed"]
    daily_stats["completion_rate"] = (daily_stats["completed"] / daily_stats["total_created"] * 100).round(1)
    
    # Create line chart
    fig = go.Figure()
    
    fig.add_trace(go.Scatter(
        x=daily_stats["date"],
        y=daily_stats["total_created"],
        mode="lines+markers",
        name="Created",
        line=dict(color="#007bff")
    ))
    
    fig.add_trace(go.Scatter(
        x=daily_stats["date"],
        y=daily_stats["completed"],
        mode="lines+markers",
        name="Completed",
        line=dict(color="#28a745")
    ))
    
    fig.update_layout(
        title="Daily Todo Creation vs Completion",
        xaxis_title="Date",
        yaxis_title="Number of Todos",
        hovermode="x unified",
        height=400
    )
    
    st.plotly_chart(fig, use_container_width=True)


def render_upcoming_and_overdue():
    """Render upcoming and overdue tasks"""
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("⏰ Upcoming Tasks (24h)")
        upcoming = st.session_state.upcoming_todos
        
        if upcoming:
            for todo in upcoming[:5]:  # Show top 5
                due_str = todo.due_date.strftime("%m/%d %H:%M") if todo.due_date else "No due date"
                priority_emoji = {1: "🟢", 2: "🟡", 3: "🟠", 4: "🔴"}[todo.priority]
                
                st.write(f"{priority_emoji} **{todo.title}**")
                st.caption(f"Due: {due_str}")
                st.divider()
            
            if len(upcoming) > 5:
                st.caption(f"... and {len(upcoming) - 5} more")
        else:
            st.info("No upcoming tasks in the next 24 hours")
    
    with col2:
        st.subheader("🚨 Overdue Tasks")
        overdue = st.session_state.overdue_todos
        
        if overdue:
            for todo in overdue[:5]:  # Show top 5
                days_overdue = (datetime.utcnow() - todo.due_date).days if todo.due_date else 0
                priority_emoji = {1: "🟢", 2: "🟡", 3: "🟠", 4: "🔴"}[todo.priority]
                
                st.write(f"{priority_emoji} **{todo.title}**")
                st.caption(f"Overdue by {days_overdue} days")
                st.divider()
            
            if len(overdue) > 5:
                st.caption(f"... and {len(overdue) - 5} more")
        else:
            st.success("✅ No overdue tasks!")


def render_dashboard_sidebar():
    """Render dashboard-related sidebar options"""
    st.sidebar.header("📊 Dashboard Options")
    
    # Refresh data
    if st.sidebar.button("🔄 Refresh Data"):
        try:
            load_dashboard_data()
            st.rerun()
        except Exception as e:
            set_error(f"Failed to refresh data: {str(e)}")
    
    # Date range selector
    with st.sidebar.expander("📅 Date Range"):
        date_range = st.date_input(
            "Select date range",
            value=(
                datetime.now().date() - timedelta(days=7),
                datetime.now().date()
            ),
            help="Select date range for analysis"
        )
    
    # Export options
    with st.sidebar.expander("💾 Export Options"):
        if st.button("📄 Export Summary"):
            export_dashboard_summary()
        
        if st.button("📊 Export Charts"):
            st.info("Chart export coming soon!")


def export_dashboard_summary():
    """Export dashboard summary as text"""
    try:
        stats = st.session_state.dashboard_stats
        
        summary = f"""
Dashboard Summary - {datetime.now().strftime('%Y-%m-%d %H:%M')}
{'='*50}

Overview:
- Total Tasks: {stats['total']}
- Completed: {stats['completed']}
- Pending: {stats['pending']}
- Overdue: {stats['overdue']}
- Upcoming (24h): {stats['upcoming_24h']}

Priority Distribution:
- Urgent: {stats['by_priority'].get('urgent', 0)}
- High: {stats['by_priority'].get('high', 0)}
- Medium: {stats['by_priority'].get('medium', 0)}
- Low: {stats['by_priority'].get('low', 0)}

Completion Rate: {(stats['completed'] / stats['total'] * 100):.1f}%
        """
        
        st.sidebar.download_button(
            label="📥 Download Summary",
            data=summary,
            file_name=f"dashboard_summary_{datetime.now().strftime('%Y%m%d_%H%M')}.txt",
            mime="text/plain"
        )
        
    except Exception as e:
        st.sidebar.error(f"Export failed: {str(e)}")
