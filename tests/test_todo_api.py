"""
Tests for todo API endpoints.
"""
import pytest
from datetime import datetime

from src.shared.schemas import TodoCreate, Priority


class TestTodoEndpoints:
    """Test todo CRUD endpoints"""
    
    def test_get_empty_todos(self, test_client):
        """Test getting todos when database is empty"""
        response = test_client.get("/api/todos/")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data["data"] == []
    
    def test_create_todo(self, test_client, sample_todo_data):
        """Test creating a new todo"""
        response = test_client.post("/api/todos/", json=sample_todo_data)
        assert response.status_code == 201
        
        data = response.json()
        assert data["success"] is True
        assert data["data"]["title"] == sample_todo_data["title"]
        assert data["data"]["completed"] is False
        assert "id" in data["data"]
    
    def test_get_todo_by_id(self, test_client, sample_todo_data):
        """Test getting a specific todo by ID"""
        # Create a todo first
        create_response = test_client.post("/api/todos/", json=sample_todo_data)
        created_todo = create_response.json()["data"]
        
        # Get the todo by ID
        response = test_client.get(f"/api/todos/{created_todo['id']}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data["data"]["id"] == created_todo["id"]
        assert data["data"]["title"] == sample_todo_data["title"]
    
    def test_get_nonexistent_todo(self, test_client):
        """Test getting a todo that doesn't exist"""
        response = test_client.get("/api/todos/999")
        assert response.status_code == 404
    
    def test_update_todo(self, test_client, sample_todo_data):
        """Test updating a todo"""
        # Create a todo first
        create_response = test_client.post("/api/todos/", json=sample_todo_data)
        created_todo = create_response.json()["data"]
        
        # Update the todo
        update_data = {"title": "Updated Todo", "completed": True}
        response = test_client.put(f"/api/todos/{created_todo['id']}", json=update_data)
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data["data"]["title"] == "Updated Todo"
        assert data["data"]["completed"] is True
    
    def test_toggle_todo_completion(self, test_client, sample_todo_data):
        """Test toggling todo completion status"""
        # Create a todo first
        create_response = test_client.post("/api/todos/", json=sample_todo_data)
        created_todo = create_response.json()["data"]
        
        # Toggle completion
        response = test_client.patch(f"/api/todos/{created_todo['id']}/toggle")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        assert data["data"]["completed"] is True
        
        # Toggle back
        response = test_client.patch(f"/api/todos/{created_todo['id']}/toggle")
        assert response.status_code == 200
        
        data = response.json()
        assert data["data"]["completed"] is False
    
    def test_delete_todo(self, test_client, sample_todo_data):
        """Test deleting a todo"""
        # Create a todo first
        create_response = test_client.post("/api/todos/", json=sample_todo_data)
        created_todo = create_response.json()["data"]
        
        # Delete the todo
        response = test_client.delete(f"/api/todos/{created_todo['id']}")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        
        # Verify it's deleted
        get_response = test_client.get(f"/api/todos/{created_todo['id']}")
        assert get_response.status_code == 404
    
    def test_get_todos_with_filters(self, test_client):
        """Test getting todos with various filters"""
        # Create some test todos
        todos_data = [
            {"title": "Todo 1", "priority": 1, "completed": False},
            {"title": "Todo 2", "priority": 3, "completed": True},
            {"title": "Todo 3", "priority": 1, "completed": False},
        ]
        
        for todo_data in todos_data:
            test_client.post("/api/todos/", json=todo_data)
        
        # Test completion filter
        response = test_client.get("/api/todos/?completed=false")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        
        # Test priority filter
        response = test_client.get("/api/todos/?priority=1")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 2
        
        # Test search filter
        response = test_client.get("/api/todos/?search=Todo 1")
        assert response.status_code == 200
        data = response.json()
        assert len(data["data"]) == 1
        assert data["data"][0]["title"] == "Todo 1"
    
    def test_get_todo_stats(self, test_client):
        """Test getting todo statistics"""
        # Create some test todos
        todos_data = [
            {"title": "Todo 1", "priority": 1, "completed": False},
            {"title": "Todo 2", "priority": 3, "completed": True},
            {"title": "Todo 3", "priority": 4, "completed": False},
        ]
        
        for todo_data in todos_data:
            test_client.post("/api/todos/", json=todo_data)
        
        response = test_client.get("/api/todos/stats/overview")
        assert response.status_code == 200
        
        data = response.json()
        assert data["success"] is True
        
        stats = data["data"]
        assert stats["total"] == 3
        assert stats["completed"] == 1
        assert stats["pending"] == 2
