# DeepResearchAgent Web Interface

A modern web interface for DeepResearchAgent built with FastAPI and React, featuring real-time streaming capabilities and an intuitive chat interface.

## 🏗️ Architecture

This project implements the concept outlined in `Concept.txt`, providing:

- **FastAPI Backend**: RESTful API with WebSocket support for real-time agent streaming
- **React Frontend**: Modern TypeScript interface with Tailwind CSS
- **Real-time Communication**: WebSocket integration for streaming agent execution
- **Agent Adapter**: Seamless integration with DeepResearchAgent's AsyncMultiStepAgent
- **Session Management**: Support for multiple concurrent agent conversations

## 🚀 Quick Start

### Prerequisites

1. Python 3.11+
2. Node.js 16+
3. DeepResearchAgent properly configured
4. Redis (optional, for advanced session management)

### Backend Setup

```bash
cd backend

# Install dependencies
pip install -r requirements.txt

# Copy and configure environment variables
cp .env.example .env
# Edit .env and add your API keys from DeepResearchAgent

# Start the server
python -m app.main
```

The backend will be available at `http://localhost:8000`

### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start the development server
npm start
```

The frontend will be available at `http://localhost:3000`

## 📚 API Documentation

Once the backend is running, visit:
- API Documentation: `http://localhost:8000/docs`
- WebSocket Endpoint: `ws://localhost:8000/api/v1/chat/stream`

## 🎯 Key Features

### Real-time Agent Streaming
Watch agents think, plan, and execute tools in real-time through WebSocket streaming of AsyncMultiStepAgent execution steps.

### Multi-Agent Support
- Planning Agent (hierarchical coordination)
- Deep Researcher Agent (web research)
- Deep Analyzer Agent (systematic analysis)  
- Browser Use Agent (web interaction)
- General Agent (versatile tasks)

### Advanced Chat Interface
- Markdown rendering with syntax highlighting
- Agent step visualization
- Tool execution tracking
- Session management
- Connection status monitoring

### Tool Integration
All DeepResearchAgent tools are accessible:
- Web search and crawling
- Python code execution
- File reading and analysis
- Browser automation
- MCP tool integration

## 🔧 Configuration

### Backend Configuration

Key settings in `backend/app/core/config.py`:

```python
# CORS origins for frontend
backend_cors_origins = ["http://localhost:3000"]

# DeepResearchAgent integration
deepresearch_agent_path = "../DeepResearchAgent"
default_model_id = "gpt-4.1"
max_concurrent_sessions = 10
```

### Environment Variables

Copy environment variables from your DeepResearchAgent `.env` file:
- `OPENAI_API_KEY`
- `ANTHROPIC_API_KEY`
- `GOOGLE_API_KEY`
- Other model provider keys

## 🏃‍♂️ Development

### Project Structure

```
├── backend/                 # FastAPI backend
│   ├── app/
│   │   ├── api/v1/         # API endpoints
│   │   ├── core/           # Configuration & dependencies
│   │   ├── models/         # Pydantic models
│   │   ├── services/       # Business logic
│   │   └── utils/          # DeepResearchAgent adapters
├── frontend/               # React frontend
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── hooks/          # Custom hooks
│   │   ├── store/          # Zustand state management
│   │   └── types/          # TypeScript definitions
└── shared/                 # Shared utilities (future)
```

### Key Integration Points

1. **Agent Adapter** (`backend/app/utils/adapters.py`):
   - Integrates DeepResearchAgent's `create_agent()` and streaming capabilities
   - Converts agent steps to WebSocket messages

2. **WebSocket Manager** (`backend/app/utils/websocket_manager.py`):
   - Manages real-time connections
   - Handles session-based broadcasting

3. **React Hooks** (`frontend/src/hooks/useWebSocket.ts`):
   - WebSocket connection management
   - Automatic reconnection
   - Message handling

## 🔍 WebSocket Message Types

The WebSocket interface supports these message types:

```typescript
type WebSocketMessage = 
  | { type: 'agent_step', data: AgentStep }
  | { type: 'tool_call', data: ToolCall }
  | { type: 'agent_thinking', data: string }
  | { type: 'final_answer', data: string }
  | { type: 'error', data: ErrorDetails }
  | { type: 'session_status', data: SessionInfo }
```

## 🚀 Production Deployment

### Backend

```bash
# Production WSGI server
pip install gunicorn
gunicorn -w 4 -k uvicorn.workers.UvicornWorker app.main:app
```

### Frontend

```bash
# Build for production
npm run build

# Serve static files (nginx, apache, etc.)
```

### Docker (Recommended)

Docker configurations can be added for containerized deployment.

## 🛟 Troubleshooting

### Common Issues

1. **WebSocket Connection Failed**
   - Check that backend is running on port 8000
   - Verify CORS configuration
   - Check browser console for errors

2. **Agent Creation Failed**
   - Ensure DeepResearchAgent is properly configured
   - Check API keys in environment variables
   - Verify model availability

3. **Import Errors**
   - Check that DeepResearchAgent path is correct in config
   - Ensure all dependencies are installed

### Debug Mode

Enable debug logging by setting `DEBUG=true` in backend `.env` file.

## 🤝 Contributing

1. Follow the existing code structure
2. Add proper TypeScript types
3. Include error handling
4. Test WebSocket functionality
5. Update documentation

## 📄 License

Same license as DeepResearchAgent project.

---

Built with ❤️ using FastAPI, React, and DeepResearchAgent