# Natural Language Todo List Application

This is a comprehensive, production-ready Natural Language Todo List application built with Python, FastAPI, Streamlit, and LangChain. Users can create and manage tasks through natural language conversation, making task management intuitive and efficient.

## 🚀 Quick Start

### Option 1: Automated Setup (Recommended)

```bash
# 1. Clone the repository
git clone https://github.com/wildcraft958/To-do-list-python.git
cd To-do-list-python

# 2. Run setup script
./setup.sh

# 3. Edit .env file with your OpenRouter API key
nano .env

# 4. Start the application
./start.sh
```

### Option 2: Manual Setup

```bash
# 1. Create virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Configure environment
cp .env.example .env
# Edit .env with your OpenRouter API key

# 4. Initialize database
cd src/backend
python -c "from models.config import init_database; init_database()"
cd ../..

# 5. Start backend
cd src/backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload &

# 6. Start frontend
cd src/frontend
streamlit run app.py --server.port 8501
```

### Option 3: Docker (Production)

```bash
# 1. Set environment variables
export OPENROUTER_API_KEY=your_api_key_here

# 2. Start with Docker Compose
docker-compose up --build
```

## 🎯 Features

### Core Functionality
- **Natural Language Task Creation**: "Add a reminder to call John tomorrow at 3 PM"
- **Smart AI Processing**: Automatic extraction of title, description, priority, and due dates
- **Interactive Chat Interface**: Conversational flow with confirmation workflow
- **Complete Task Management**: Full CRUD operations with filtering and search
- **Real-time Dashboard**: Statistics, charts, and progress tracking

### AI & Language Processing
- **Multiple AI Models**: Support for DeepSeek R1, Qwen, Llama Scout, Gemma via OpenRouter
- **Context Awareness**: Maintains conversation context across interactions
- **Priority Detection**: Automatically detects urgency from language cues
- **Date/Time Parsing**: Natural language date parsing ("tomorrow", "next Friday", etc.)

### User Interface
- **Streamlit Frontend**: Modern, responsive web interface
- **Chat Experience**: WhatsApp/ChatGPT-like conversation interface
- **Task Confirmation**: Review and modify AI-extracted details before creation
- **Multiple Views**: Chat, Todo List, and Dashboard tabs

### Backend Architecture
- **FastAPI REST API**: High-performance async API with automatic documentation
- **SQLite Database**: Local storage with SQLAlchemy ORM
- **Comprehensive Logging**: Structured logging for debugging and monitoring
- **Error Handling**: Graceful error handling with user-friendly messages

## 📋 Usage Examples

### Natural Language Commands

```text
"Add a reminder to call John tomorrow at 3 PM"
→ Creates: Title: "Call John", Due: Tomorrow 3:00 PM, Priority: Medium

"Urgent: Submit the quarterly report by Friday"
→ Creates: Title: "Submit the quarterly report", Due: Friday, Priority: Urgent

"Remind me to buy groceries this evening"
→ Creates: Title: "Buy groceries", Due: Today evening, Priority: Medium

"Schedule a dentist appointment next week"
→ Creates: Title: "Dentist appointment", Due: Next week, Priority: Medium

"High priority task to review the contract"
→ Creates: Title: "Review the contract", Priority: High
```

### API Endpoints

```bash
# Get all todos
curl http://localhost:8000/api/todos/

# Create todo via natural language
curl -X POST http://localhost:8000/api/chat/message \
  -H "Content-Type: application/json" \
  -d '{"message": "Add a task to review budget tomorrow"}'

# Get todo statistics
curl http://localhost:8000/api/todos/stats/overview

# API documentation
open http://localhost:8000/docs
```

## 🏗️ Architecture

### System Components

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Streamlit     │    │    FastAPI      │    │   OpenRouter    │
│   Frontend      │◄──►│    Backend      │◄──►│   AI Models     │
│                 │    │                 │    │                 │
│ • Chat UI       │    │ • REST API      │    │ • DeepSeek R1   │
│ • Todo List     │    │ • LangChain     │    │ • Qwen          │
│ • Dashboard     │    │ • SQLAlchemy    │    │ • Llama Scout   │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                              │
                              ▼
                       ┌─────────────────┐
                       │   SQLite DB     │
                       │                 │
                       │ • Todos         │
                       │ • Chat History  │
                       └─────────────────┘
```

### Data Flow

1. **User Input**: Natural language message in Streamlit chat
2. **API Request**: Frontend sends message to FastAPI backend
3. **AI Processing**: LangChain agent processes message via OpenRouter
4. **Task Extraction**: AI extracts structured todo information
5. **User Confirmation**: Frontend displays extracted details for approval
6. **Database Storage**: Confirmed todo saved to SQLite database
7. **UI Update**: Todo list updates with new task

## 🔧 Configuration

### Environment Variables

```bash
# Required
OPENROUTER_API_KEY=your_openrouter_api_key_here

# Optional
DATABASE_URL=sqlite:///./todos.db
API_BASE_URL=http://localhost:8000
DEFAULT_AI_MODEL=deepseek/deepseek-r1
AI_TEMPERATURE=0.1
ENVIRONMENT=development
LOG_LEVEL=INFO
```

### OpenRouter Setup

1. Visit [OpenRouter.ai](https://openrouter.ai/)
2. Sign up for an account
3. Generate an API key
4. Add credit to your account (pay-per-use pricing)
5. Add the key to your `.env` file

### Supported AI Models

- **DeepSeek R1**: Advanced reasoning model (default)
- **Qwen**: Alibaba's language model
- **Llama Scout**: Meta's language model
- **Gemma**: Google's efficient model

## 🧪 Testing

```bash
# Run all tests
./test.sh

# Run specific test file
python -m pytest tests/test_todo_api.py -v

# Run with coverage
coverage run -m pytest tests/
coverage report
```

## 🚀 Deployment

### Vercel (FastAPI Backend)

```bash
# Install Vercel CLI
npm i -g vercel

# Deploy backend
cd src/backend
vercel

# Set environment variables in Vercel dashboard
```

### Streamlit Cloud (Frontend)

1. Push code to GitHub
2. Connect repository to [Streamlit Cloud](https://streamlit.io/cloud)
3. Set environment variables in Streamlit Cloud dashboard
4. Deploy automatically on push

### Docker Production

```bash
# Build and run
docker-compose -f docker-compose.prod.yml up --build

# Scale services
docker-compose up --scale frontend=2
```

## 📊 Monitoring & Logging

### Application Logs

```bash
# View logs in development
tail -f logs/app.log

# Docker logs
docker-compose logs -f

# Specific service logs
docker-compose logs backend
```

### Health Checks

```bash
# Backend health
curl http://localhost:8000/health

# Frontend health (Docker)
curl http://localhost:8501/_stcore/health
```

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Make changes and add tests
4. Commit changes (`git commit -m 'Add amazing feature'`)
5. Push to branch (`git push origin feature/amazing-feature`)
6. Open Pull Request

### Development Guidelines

- Follow PEP 8 style guidelines
- Add type hints to all functions
- Write comprehensive tests for new features
- Update documentation for API changes
- Use conventional commit messages

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **OpenRouter** for AI model access
- **LangChain** for conversation orchestration
- **FastAPI** for the robust backend framework
- **Streamlit** for the intuitive frontend
- **SQLAlchemy** for database management

## 📞 Support

- **Documentation**: This README and inline code comments
- **Issues**: [GitHub Issues](https://github.com/wildcraft958/To-do-list-python/issues)
- **Discussions**: [GitHub Discussions](https://github.com/wildcraft958/To-do-list-python/discussions)

---

**Built with ❤️ using Python, FastAPI, Streamlit, and LangChain**
