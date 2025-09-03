"""
Todo API endpoints.
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, Path
from sqlalchemy.orm import Session

from ..models import get_db
from ..services import TodoService
from ...shared.schemas import (
    Todo, TodoCreate, TodoUpdate, TodoListResponse, TodoResponse, 
    APIResponse, Priority
)
from ..utils.logging import get_logger, log_todo_created

router = APIRouter(prefix="/api/todos", tags=["todos"])
logger = get_logger("todo_api")


@router.get("/", response_model=TodoListResponse)
async def get_todos(
    skip: int = Query(0, ge=0, description="Number of todos to skip"),
    limit: int = Query(100, ge=1, le=1000, description="Maximum number of todos to return"),
    completed: Optional[bool] = Query(None, description="Filter by completion status"),
    priority: Optional[Priority] = Query(None, description="Filter by priority level"),
    search: Optional[str] = Query(None, description="Search in title and description"),
    db: Session = Depends(get_db)
):
    """Get all todos with optional filtering and pagination"""
    try:
        todo_service = TodoService(db)
        todos = todo_service.get_todos(
            skip=skip,
            limit=limit,
            completed=completed,
            priority=priority,
            search=search
        )
        
        return TodoListResponse(
            success=True,
            message=f"Retrieved {len(todos)} todos",
            data=todos
        )
    except Exception as e:
        logger.error(f"Error getting todos: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/{todo_id}", response_model=TodoResponse)
async def get_todo(todo_id: int, db: Session = Depends(get_db)):
    """Get a specific todo by ID"""
    try:
        todo_service = TodoService(db)
        todo = todo_service.get_todo(todo_id)
        
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        
        return TodoResponse(
            success=True,
            message="Todo retrieved successfully",
            data=todo
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting todo {todo_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.post("/", response_model=TodoResponse, status_code=201)
async def create_todo(
    todo_data: TodoCreate,
    db: Session = Depends(get_db)
):
    """Create a new todo"""
    try:
        todo_service = TodoService(db)
        todo = todo_service.create_todo(todo_data)
        
        # Log the todo creation
        log_todo_created(todo.id, todo.title, "api_direct")
        
        return TodoResponse(
            success=True,
            message="Todo created successfully",
            data=todo
        )
    except Exception as e:
        logger.error(f"Error creating todo: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: int,
    todo_update: TodoUpdate,
    db: Session = Depends(get_db)
):
    """Update an existing todo"""
    try:
        todo_service = TodoService(db)
        todo = todo_service.update_todo(todo_id, todo_update)
        
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        
        return TodoResponse(
            success=True,
            message="Todo updated successfully",
            data=todo
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error updating todo {todo_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.delete("/{todo_id}", response_model=APIResponse)
async def delete_todo(todo_id: int, db: Session = Depends(get_db)):
    """Delete a todo"""
    try:
        todo_service = TodoService(db)
        success = todo_service.delete_todo(todo_id)
        
        if not success:
            raise HTTPException(status_code=404, detail="Todo not found")
        
        return APIResponse(
            success=True,
            message="Todo deleted successfully"
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting todo {todo_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.patch("/{todo_id}/toggle", response_model=TodoResponse)
async def toggle_todo_completion(todo_id: int, db: Session = Depends(get_db)):
    """Toggle the completion status of a todo"""
    try:
        todo_service = TodoService(db)
        todo = todo_service.toggle_completion(todo_id)
        
        if not todo:
            raise HTTPException(status_code=404, detail="Todo not found")
        
        status = "completed" if todo.completed else "pending"
        return TodoResponse(
            success=True,
            message=f"Todo marked as {status}",
            data=todo
        )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error toggling todo {todo_id}: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/stats/overview", response_model=APIResponse)
async def get_todo_stats(db: Session = Depends(get_db)):
    """Get todo statistics overview"""
    try:
        todo_service = TodoService(db)
        stats = todo_service.get_stats()
        
        return APIResponse(
            success=True,
            message="Statistics retrieved successfully",
            data=stats
        )
    except Exception as e:
        logger.error(f"Error getting todo stats: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/overdue/list", response_model=TodoListResponse)
async def get_overdue_todos(db: Session = Depends(get_db)):
    """Get all overdue todos"""
    try:
        todo_service = TodoService(db)
        todos = todo_service.get_overdue_todos()
        
        return TodoListResponse(
            success=True,
            message=f"Retrieved {len(todos)} overdue todos",
            data=todos
        )
    except Exception as e:
        logger.error(f"Error getting overdue todos: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")


@router.get("/upcoming/{hours}", response_model=TodoListResponse)
async def get_upcoming_todos(
    hours: int = Path(description="Hours ahead to check for upcoming todos", ge=1, le=168),
    db: Session = Depends(get_db)
):
    """Get todos due within the specified number of hours"""
    try:
        todo_service = TodoService(db)
        todos = todo_service.get_upcoming_todos(hours)
        
        return TodoListResponse(
            success=True,
            message=f"Retrieved {len(todos)} upcoming todos",
            data=todos
        )
    except Exception as e:
        logger.error(f"Error getting upcoming todos: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
