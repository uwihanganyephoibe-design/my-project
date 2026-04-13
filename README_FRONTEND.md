# 🤖 AI ChatBot Frontend with Intelligent Model Selection

A modern React frontend for your AI ChatBot that automatically selects the best model based on the type of question asked.

## 📋 Prerequisites

- Node.js 16+ installed
- Python 3.8+ installed
- Ollama running locally with models installed
- Backend server running (see Backend Setup)

## 🚀 Quick Start

### 1. Install Dependencies

```bash
# Backend dependencies
cd chatBot
npm install

# Frontend dependencies
cd frontend
npm install
```

### 2. Start the Backend Server

```bash
# From the chatBot directory
npm start
```

The backend will start on `http://localhost:3000`

### 3. Start the Frontend

```bash
# From the frontend directory
npm start
```

The frontend will start on `http://localhost:3001`

### 4. Open Your Browser

Navigate to `http://localhost:3001` to use the chat interface.

## 🎯 Features

### Intelligent Model Selection
The chatbot automatically chooses the best AI model based on your question:

| Question Type | Example | Selected Model |
|---------------|---------|----------------|
| **Math** | "What is 15% of 250?" | 🟠 deepseek-r1:7b |
| **Coding** | "Write a Python function" | 🟠 deepseek-r1:7b |
| **Creative** | "Write a short story" | 🟢 gemma3:latest |
| **Research** | "Research climate change" | 🔴 llama3:latest |
| **Conversation** | "Hello! How are you?" | 🔵 mistral:latest |

### Frontend Features
- **Real-time Model Display**: See which model is being used
- **Tool Usage Indicators**: Know when web search or calculator tools are used
- **Conversation History**: Full chat history with timestamps
- **Responsive Design**: Works on desktop and mobile
- **Modern UI**: Clean, gradient-based design with smooth animations

## 🧪 Testing

### Test Client
Use the built-in test client to verify everything works:

```bash
# From the chatBot directory
npm test
```

This will run comprehensive tests covering:
- Math questions (auto-selects deepseek-r1:7b)
- Coding questions (auto-selects deepseek-r1:7b)
- Creative questions (auto-selects gemma3:latest)
- Research questions (auto-selects llama3:latest)
- Conversation (auto-selects mistral:latest)
- Tool usage (calculator, web search)

### Manual Testing
You can also test individual endpoints:

```bash
# Test a math question
curl -X POST http://localhost:3000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "What is 15% of 250?", "autoSelectModel": true}'

# View conversation history
curl http://localhost:3000/history

# Check server health
curl http://localhost:3000/health

# List available models
curl http://localhost:3000/models
```

## 🎨 UI Components

### Chat Interface
- **Message Bubbles**: Different colors for user vs AI messages
- **Model Badges**: Color-coded badges showing which model was used
- **Tool Indicators**: Icons showing when tools were used
- **Timestamps**: Shows when each message was sent
- **Loading States**: Smooth loading animations

### Model Selection Display
- **Current Model**: Shows the active model
- **Auto-Select Status**: Indicates if intelligent selection is enabled
- **Color Coding**: Each model has a unique color for easy identification

## 🔧 Configuration

### Environment Variables
You can configure the backend using environment variables:

```bash
# Server port
PORT=3000

# Ollama configuration
OLLAMA_BASE_URL=http://localhost:11434
PRIMARY_MODEL=mistral:latest
```

### Model Configuration
Edit `src/config/settings.py` to modify:
- Available models
- Model capabilities
- Default model
- Ollama URL

## 📁 Project Structure

```
chatBot/
├── frontend/                    # React frontend
│   ├── src/
│   │   ├── App.js              # Main chat component
│   │   ├── App.css             # Chat styling
│   │   ├── index.js            # React entry point
│   │   └── index.css           # Global styles
│   ├── public/
│   │   └── index.html          # HTML template
│   ├── package.json            # Frontend dependencies
│   └── test-client.js          # Test client
├── server.js                   # Express backend server
├── package.json                # Backend dependencies
├── chatbot_intelligent.py      # Intelligent chatbot
├── src/
│   ├── intelligent/
│   │   └── model_selector.py   # Model selection logic
│   ├── config/
│   │   └── settings.py         # Configuration
│   └── tools/                  # Tool integrations
└── README_FRONTEND.md          # This file
```

## 🎯 API Endpoints

### Chat
```http
POST /chat
Content-Type: application/json

{
  "message": "What is 15% of 250?",
  "autoSelectModel": true,
  "preferredModel": "mistral:latest"
}
```

**Response:**
```json
{
  "response": "15% of 250 is 37.5",
  "modelUsed": "deepseek-r1:7b",
  "usedTools": ["calculator"]
}
```

### History
```http
GET /history
```

**Response:**
```json
{
  "messageCount": 10,
  "messages": [
    {
      "role": "user",
      "content": "Hello!",
      "timestamp": "2024-01-01T12:00:00.000Z"
    }
  ]
}
```

### Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-01T12:00:00.000Z",
  "messageCount": 5
}
```

## 🚀 Deployment

### Development
```bash
# Terminal 1: Backend
npm start

# Terminal 2: Frontend
cd frontend && npm start
```

### Production
```bash
# Build frontend
cd frontend && npm run build

# Serve built files with backend
# (configure server.js to serve static files)
```

## 🐛 Troubleshooting

### Common Issues

**"Connection refused" error**
- Make sure the backend server is running on port 3000
- Check that Ollama is running locally

**"Model not found" error**
- Install the required models in Ollama:
  ```bash
  ollama pull mistral:latest
  ollama pull deepseek-r1:7b
  ollama pull gemma3:latest
  ollama pull llama3:latest
  ```

**"Python not found" error**
- Make sure Python 3.8+ is installed and in your PATH
- Install required Python packages: `pip install langchain langchain-ollama`

**Frontend not loading**
- Check that you're in the correct directory
- Ensure all dependencies are installed: `npm install`

## 🎉 Enjoy!

Your intelligent chatbot is now ready! It will automatically select the best model for each question, providing optimal responses for different types of tasks.

Try asking:
- Math questions: "What is 15% of 250?"
- Coding questions: "Write a Python function to sort a list"
- Creative questions: "Write a story about a robot"
- Research questions: "Explain quantum computing"
- Simple conversation: "Hello! How are you?"
