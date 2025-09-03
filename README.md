# Natural Language Todo List Application

A sophisticated todo list application that enables users to create and manage tasks through natural language conversation using Python, FastAPI, Streamlit, and LangChain with OpenRouter integration.

## 🚀 Features

- **Natural Language Task Creation**: Create todos using conversational AI (e.g., "Add a reminder to call John tomorrow at 3 PM")
- **Interactive Chat Interface**: Streamlit-powered chat experience with real-time conversation
- **Smart Task Processing**: AI-powered task extraction with priority and due date detection
- **Confirmation Workflow**: Review and approve AI-generated task suggestions
- **Modern API Backend**: FastAPI with SQLAlchemy ORM and RESTful endpoints
- **Persistent Storage**: SQLite database with chat history and task management

## 🏗️ Architecture

- **Frontend**: Streamlit with chat interface
- **Backend**: FastAPI with async support
- **Database**: SQLite with SQLAlchemy ORM
- **AI Integration**: LangChain + OpenRouter (DeepSeek R1, Qwen, Llama Scout, Gemma)

## 📦 Installation

1. Clone the repository:
```bash
git clone https://github.com/wildcraft958/To-do-list-python.git
cd To-do-list-python
```

2. Create and activate virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your OpenRouter API key
```

## 🚀 Running the Application

1. Start the FastAPI backend:
```bash
cd src/backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

2. Start the Streamlit frontend:
```bash
cd src/frontend
streamlit run app.py
```

3. Open your browser to `http://localhost:8501`

## 📁 Project Structure

```
To-do-list-python/
├── src/
│   ├── backend/                 # FastAPI backend
│   │   ├── api/                 # API endpoints
│   │   ├── models/              # Database models
│   │   ├── services/            # Business logic
│   │   ├── utils/               # Utilities (LangChain agent)
│   │   └── main.py              # FastAPI app entry point
│   ├── frontend/                # Streamlit frontend
│   │   ├── components/          # UI components
│   │   ├── utils/               # Frontend utilities
│   │   └── app.py               # Streamlit app entry point
│   └── shared/                  # Shared models/schemas
├── tests/                       # Test files
├── docs/                        # Documentation
├── requirements.txt             # Python dependencies
└── README.md                    # This file
```

## 🔧 Configuration

Create a `.env` file in the root directory:

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
DATABASE_URL=sqlite:///./todos.db
API_BASE_URL=http://localhost:8000
CORS_ORIGINS=["http://localhost:8501"]
```

## 🧪 Testing

Run tests with pytest:
```bash
pytest tests/
```

## 🐳 Docker Deployment

Build and run with Docker Compose:
```bash
docker-compose up --build
```

## 📝 Usage Examples

### Natural Language Task Creation

- "Add a reminder to call John tomorrow at 3 PM"
- "Urgent: Submit the quarterly report by Friday"
- "Schedule a dentist appointment next week"
- "Remind me to buy groceries this evening"

### API Endpoints

- `GET /api/todos` - List all todos
- `POST /api/todos` - Create new todo
- `PUT /api/todos/{id}` - Update todo
- `DELETE /api/todos/{id}` - Delete todo
- `POST /api/chat` - Process natural language input

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- OpenRouter for AI model access
- LangChain for conversation orchestration
- FastAPI for the robust backend framework
- Streamlit for the intuitive frontend