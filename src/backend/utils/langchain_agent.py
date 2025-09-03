"""
LangChain agent for natural language todo processing.
"""
import os
import json
from typing import Dict, Any, Optional, Tuple
from datetime import datetime

from langchain.agents import initialize_agent, AgentType
from langchain.tools import BaseTool
from langchain.schema import BaseMessage
from langchain.memory import ConversationBufferMemory
from langchain_openai import ChatOpenAI

from ...shared.schemas import TodoCreate, Priority
from ...shared.utils import parse_datetime_from_text, extract_priority_from_text, clean_text


class TodoExtractionTool(BaseTool):
    """Tool for extracting todo information from natural language"""
    
    name = "extract_todo"
    description = "Extract todo task information from natural language text"
    
    def _run(self, text: str) -> str:
        """Extract todo information and return as JSON string"""
        try:
            extracted = extract_todo_from_text(text)
            return json.dumps(extracted, default=str)
        except Exception as e:
            return f"Error extracting todo: {str(e)}"
    
    async def _arun(self, text: str) -> str:
        """Async version of the tool"""
        return self._run(text)


def extract_todo_from_text(text: str) -> Dict[str, Any]:
    """
    Extract todo information from natural language text.
    This is a rule-based approach - in production, you might want to use
    more sophisticated NLP or fine-tuned models.
    """
    cleaned_text = clean_text(text)
    
    # Extract due date
    due_date = parse_datetime_from_text(text)
    
    # Extract priority
    priority = extract_priority_from_text(text)
    
    # Extract title and description
    title, description = extract_title_and_description(cleaned_text)
    
    return {
        "title": title,
        "description": description,
        "priority": priority,
        "due_date": due_date,
        "completed": False
    }


def extract_title_and_description(text: str) -> Tuple[str, Optional[str]]:
    """
    Extract title and description from cleaned text.
    Simple heuristic: first sentence is title, rest is description.
    """
    if not text:
        return "Untitled Task", None
    
    # Split by common sentence endings
    sentences = []
    for delimiter in ['. ', '! ', '? ', '\n']:
        if delimiter in text:
            parts = text.split(delimiter, 1)
            sentences = [parts[0].strip(), parts[1].strip() if len(parts) > 1 else None]
            break
    
    if not sentences:
        # No sentence delimiters found, use the whole text as title
        title = text[:100] + "..." if len(text) > 100 else text
        return title, None
    
    title = sentences[0]
    description = sentences[1] if sentences[1] and len(sentences[1]) > 3 else None
    
    # Ensure title is not too long
    if len(title) > 100:
        title = title[:97] + "..."
    
    return title, description


class TodoAgent:
    """LangChain-based conversational agent for todo management"""
    
    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("OPENROUTER_API_KEY")
        if not self.api_key:
            raise ValueError("OpenRouter API key is required")
        
        # Initialize the LLM with OpenRouter
        self.llm = ChatOpenAI(
            model="deepseek/deepseek-r1",  # Default model
            openai_api_key=self.api_key,
            openai_api_base="https://openrouter.ai/api/v1",
            temperature=0.1,
            max_tokens=1000
        )
        
        # Initialize tools
        self.tools = [TodoExtractionTool()]
        
        # Initialize memory for conversation context
        self.memory = ConversationBufferMemory(
            memory_key="chat_history",
            return_messages=True
        )
        
        # Initialize the agent
        self.agent = initialize_agent(
            tools=self.tools,
            llm=self.llm,
            agent=AgentType.CONVERSATIONAL_REACT_DESCRIPTION,
            memory=self.memory,
            verbose=True,
            handle_parsing_errors=True
        )
    
    def process_message(self, message: str, session_id: str) -> Dict[str, Any]:
        """
        Process a user message and extract todo information.
        Returns a dict with AI response and extracted todo data.
        """
        try:
            # Create a prompt that encourages todo extraction
            prompt = self._create_todo_prompt(message)
            
            # Get response from the agent
            response = self.agent.run(prompt)
            
            # Try to extract todo information
            extracted_todo = None
            requires_confirmation = False
            
            if self._is_todo_request(message):
                try:
                    todo_data = extract_todo_from_text(message)
                    
                    # Validate the extracted data
                    if todo_data["title"] and todo_data["title"] != "Untitled Task":
                        extracted_todo = TodoCreate(**todo_data)
                        requires_confirmation = True
                except Exception as e:
                    print(f"Error extracting todo: {e}")
            
            # Determine if conversation is complete
            conversation_complete = extracted_todo is not None and requires_confirmation
            
            return {
                "ai_response": response,
                "extracted_todo": extracted_todo,
                "requires_confirmation": requires_confirmation,
                "conversation_complete": conversation_complete
            }
            
        except Exception as e:
            return {
                "ai_response": f"I apologize, but I encountered an error processing your request: {str(e)}",
                "extracted_todo": None,
                "requires_confirmation": False,
                "conversation_complete": False
            }
    
    def _create_todo_prompt(self, message: str) -> str:
        """Create a prompt that encourages todo extraction"""
        return f"""
        You are a helpful AI assistant that specializes in todo list management. 
        Your job is to help users create, manage, and organize their tasks through natural conversation.
        
        When a user wants to create a task, you should:
        1. Understand their request completely
        2. Ask for clarification if anything is unclear
        3. Extract the task details (title, description, priority, due date)
        4. Confirm the details with the user before creating the task
        
        User message: {message}
        
        If this appears to be a request to create a task, help extract the relevant information.
        If you need more details, ask specific questions.
        Be conversational and helpful.
        """
    
    def _is_todo_request(self, message: str) -> bool:
        """
        Determine if a message is requesting todo creation.
        Simple keyword-based detection.
        """
        todo_keywords = [
            "add", "create", "remind", "schedule", "task", "todo", "need to",
            "have to", "should", "must", "don't forget", "remember"
        ]
        
        message_lower = message.lower()
        return any(keyword in message_lower for keyword in todo_keywords)
    
    def reset_conversation(self):
        """Reset the conversation memory"""
        self.memory.clear()


# Global agent instance (singleton pattern)
_agent_instance = None


def get_todo_agent() -> TodoAgent:
    """Get or create the global todo agent instance"""
    global _agent_instance
    
    if _agent_instance is None:
        _agent_instance = TodoAgent()
    
    return _agent_instance


def reset_agent():
    """Reset the global agent instance"""
    global _agent_instance
    _agent_instance = None
