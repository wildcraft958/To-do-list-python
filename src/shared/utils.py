"""
Shared utilities and constants.
"""
import uuid
from datetime import datetime, timedelta
from typing import Optional
import re


def generate_session_id() -> str:
    """Generate a unique session ID for chat conversations"""
    return str(uuid.uuid4())


def parse_datetime_from_text(text: str) -> Optional[datetime]:
    """
    Parse datetime from natural language text.
    This is a simple implementation - in production, you might want to use
    a more sophisticated library like dateutil or spacy for time parsing.
    """
    text_lower = text.lower()
    now = datetime.now()
    
    # Handle relative dates
    if "tomorrow" in text_lower:
        base_date = now + timedelta(days=1)
    elif "today" in text_lower:
        base_date = now
    elif "next week" in text_lower:
        base_date = now + timedelta(days=7)
    elif "next month" in text_lower:
        base_date = now + timedelta(days=30)
    else:
        # Try to extract specific dates (basic patterns)
        date_patterns = [
            r'(\d{1,2})/(\d{1,2})/(\d{4})',  # MM/DD/YYYY
            r'(\d{4})-(\d{1,2})-(\d{1,2})',  # YYYY-MM-DD
        ]
        
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    if '/' in pattern:
                        month, day, year = map(int, match.groups())
                        base_date = datetime(year, month, day)
                    else:
                        year, month, day = map(int, match.groups())
                        base_date = datetime(year, month, day)
                    break
                except ValueError:
                    continue
        else:
            return None
    
    # Try to extract time
    time_patterns = [
        r'(\d{1,2}):(\d{2})\s*(am|pm)',
        r'(\d{1,2})\s*(am|pm)',
        r'(\d{1,2}):(\d{2})',
    ]
    
    hour = base_date.hour
    minute = base_date.minute
    
    for pattern in time_patterns:
        match = re.search(pattern, text_lower)
        if match:
            groups = match.groups()
            if len(groups) == 3:  # Hour:Minute AM/PM
                hour = int(groups[0])
                minute = int(groups[1])
                if groups[2] == 'pm' and hour != 12:
                    hour += 12
                elif groups[2] == 'am' and hour == 12:
                    hour = 0
            elif len(groups) == 2 and groups[1] in ['am', 'pm']:  # Hour AM/PM
                hour = int(groups[0])
                minute = 0
                if groups[1] == 'pm' and hour != 12:
                    hour += 12
                elif groups[1] == 'am' and hour == 12:
                    hour = 0
            elif len(groups) == 2:  # Hour:Minute (24h format)
                hour = int(groups[0])
                minute = int(groups[1])
            break
    
    try:
        return base_date.replace(hour=hour, minute=minute, second=0, microsecond=0)
    except ValueError:
        return base_date


def extract_priority_from_text(text: str) -> int:
    """
    Extract priority level from natural language text.
    Returns priority level (1-4).
    """
    text_lower = text.lower()
    
    if any(word in text_lower for word in ['urgent', 'critical', 'asap', 'emergency']):
        return 4
    elif any(word in text_lower for word in ['high', 'important', 'priority']):
        return 3
    elif any(word in text_lower for word in ['low', 'minor', 'later']):
        return 1
    else:
        return 2  # Default to medium priority


def clean_text(text: str) -> str:
    """Clean and normalize text input"""
    if not text:
        return ""
    
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text.strip())
    
    # Remove common prefixes/suffixes that might interfere with task extraction
    prefixes_to_remove = [
        r'^(add\s+)?(a\s+)?(reminder\s+to\s+)?',
        r'^(create\s+)?(a\s+)?(task\s+to\s+)?',
        r'^(remind\s+me\s+to\s+)?',
        r'^(schedule\s+)?',
    ]
    
    for prefix in prefixes_to_remove:
        text = re.sub(prefix, '', text, flags=re.IGNORECASE)
    
    return text.strip()


def format_todo_for_display(todo: dict) -> str:
    """Format todo information for display in chat"""
    title = todo.get('title', 'Untitled Task')
    description = todo.get('description', '')
    priority = todo.get('priority', 2)
    due_date = todo.get('due_date')
    
    priority_labels = {1: "Low", 2: "Medium", 3: "High", 4: "Urgent"}
    priority_str = priority_labels.get(priority, "Medium")
    
    formatted = f"**{title}**\n"
    if description:
        formatted += f"*{description}*\n"
    formatted += f"Priority: {priority_str}\n"
    
    if due_date:
        if isinstance(due_date, str):
            formatted += f"Due: {due_date}\n"
        else:
            formatted += f"Due: {due_date.strftime('%Y-%m-%d %H:%M')}\n"
    
    return formatted
