"""
Todo service layer for business logic.
"""
from typing import List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_
from datetime import datetime

from ..models.database import TodoModel
from ...shared.schemas import TodoCreate, TodoUpdate, Todo, Priority


class TodoService:
    """Service class for todo-related business logic"""

    def __init__(self, db: Session):
        self.db = db

    def create_todo(self, todo_data: TodoCreate) -> Todo:
        """Create a new todo item"""
        db_todo = TodoModel(
            title=todo_data.title,
            description=todo_data.description,
            priority=todo_data.priority,
            due_date=todo_data.due_date,
            completed=todo_data.completed
        )
        
        self.db.add(db_todo)
        self.db.commit()
        self.db.refresh(db_todo)
        
        return Todo.model_validate(db_todo)

    def get_todo(self, todo_id: int) -> Optional[Todo]:
        """Get a todo by ID"""
        db_todo = self.db.query(TodoModel).filter(TodoModel.id == todo_id).first()
        if db_todo:
            return Todo.model_validate(db_todo)
        return None

    def get_todos(
        self,
        skip: int = 0,
        limit: int = 100,
        completed: Optional[bool] = None,
        priority: Optional[Priority] = None,
        search: Optional[str] = None,
        due_before: Optional[datetime] = None
    ) -> List[Todo]:
        """Get todos with optional filtering"""
        query = self.db.query(TodoModel)

        # Apply filters
        if completed is not None:
            query = query.filter(TodoModel.completed == completed)
        
        if priority is not None:
            query = query.filter(TodoModel.priority == priority)
        
        if search:
            search_filter = or_(
                TodoModel.title.ilike(f"%{search}%"),
                TodoModel.description.ilike(f"%{search}%")
            )
            query = query.filter(search_filter)
        
        if due_before:
            query = query.filter(
                and_(
                    TodoModel.due_date.isnot(None),
                    TodoModel.due_date <= due_before
                )
            )

        # Order by priority (desc) and created_at (desc)
        query = query.order_by(
            TodoModel.priority.desc(),
            TodoModel.created_at.desc()
        )

        db_todos = query.offset(skip).limit(limit).all()
        return [Todo.model_validate(todo) for todo in db_todos]

    def update_todo(self, todo_id: int, todo_update: TodoUpdate) -> Optional[Todo]:
        """Update an existing todo"""
        db_todo = self.db.query(TodoModel).filter(TodoModel.id == todo_id).first()
        
        if not db_todo:
            return None

        # Update only provided fields
        update_data = todo_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_todo, field, value)

        self.db.commit()
        self.db.refresh(db_todo)
        
        return Todo.model_validate(db_todo)

    def delete_todo(self, todo_id: int) -> bool:
        """Delete a todo by ID"""
        db_todo = self.db.query(TodoModel).filter(TodoModel.id == todo_id).first()
        
        if not db_todo:
            return False

        self.db.delete(db_todo)
        self.db.commit()
        return True

    def toggle_completion(self, todo_id: int) -> Optional[Todo]:
        """Toggle the completion status of a todo"""
        db_todo = self.db.query(TodoModel).filter(TodoModel.id == todo_id).first()
        
        if not db_todo:
            return None

        db_todo.completed = not db_todo.completed
        self.db.commit()
        self.db.refresh(db_todo)
        
        return Todo.model_validate(db_todo)

    def get_overdue_todos(self) -> List[Todo]:
        """Get all overdue todos"""
        now = datetime.utcnow()
        db_todos = self.db.query(TodoModel).filter(
            and_(
                TodoModel.due_date.isnot(None),
                TodoModel.due_date < now,
                TodoModel.completed == False
            )
        ).order_by(TodoModel.due_date.asc()).all()
        
        return [Todo.model_validate(todo) for todo in db_todos]

    def get_upcoming_todos(self, hours: int = 24) -> List[Todo]:
        """Get todos due within the next specified hours"""
        from datetime import timedelta
        
        now = datetime.utcnow()
        future = now + timedelta(hours=hours)
        
        db_todos = self.db.query(TodoModel).filter(
            and_(
                TodoModel.due_date.isnot(None),
                TodoModel.due_date >= now,
                TodoModel.due_date <= future,
                TodoModel.completed == False
            )
        ).order_by(TodoModel.due_date.asc()).all()
        
        return [Todo.model_validate(todo) for todo in db_todos]

    def get_stats(self) -> dict:
        """Get todo statistics"""
        total = self.db.query(TodoModel).count()
        completed = self.db.query(TodoModel).filter(TodoModel.completed == True).count()
        pending = total - completed
        
        overdue = len(self.get_overdue_todos())
        upcoming = len(self.get_upcoming_todos())
        
        priority_counts = {}
        for priority in Priority:
            count = self.db.query(TodoModel).filter(
                and_(
                    TodoModel.priority == priority,
                    TodoModel.completed == False
                )
            ).count()
            priority_counts[priority.name.lower()] = count

        return {
            "total": total,
            "completed": completed,
            "pending": pending,
            "overdue": overdue,
            "upcoming_24h": upcoming,
            "by_priority": priority_counts
        }
