# Intelligent ChatBot with Auto Model Selection

This chatbot automatically selects the best AI model based on the type of question you ask.

## 🚀 Features

- **Intelligent Model Selection**: Automatically chooses the optimal model for your task
- **Multi-Model Support**: Uses different models for different types of questions
- **Task Detection**: Analyzes questions to identify math, coding, creative, research, or conversation tasks
- **Real-time Model Switching**: Seamlessly switches between models during conversation

## 🤖 Available Models

| Model | Strengths | Best For |
|-------|-----------|-----------|
| **mistral:latest** | General, reasoning, conversation | Everyday questions, general chat |
| **deepseek-r1:7b** | Math, logic, coding, analysis | Calculations, programming, analytical tasks |
| **gemma3:latest** | Creative, writing, summarization | Stories, creative content, writing tasks |
| **llama3:latest** | Research, detailed, comprehensive | In-depth explanations, research topics |

## 📋 Usage

### Basic Usage
```bash
# Run interactive mode with auto model selection
python chatbot_intelligent.py

# Single query
python chatbot_intelligent.py --query "What is 15% of 250?"

# Show model selection reasoning
python chatbot_intelligent.py --query "Write a Python function" --show-reasoning
```

### Advanced Options
```bash
# Disable automatic model selection
python chatbot_intelligent.py --no-auto

# Force specific model
python chatbot_intelligent.py --model deepseek-r1:7b

# List available models
python chatbot_intelligent.py --list-models
```

### Interactive Commands
In interactive mode, you can use:
- `status` - Show current model and capabilities
- `models` - List all available models
- `quit` - Exit the chatbot

## 🎯 How It Works

1. **Question Analysis**: The system analyzes your question using pattern matching
2. **Task Identification**: Identifies the primary task type (math, coding, creative, research, conversation)
3. **Model Selection**: Chooses the best model based on task type and model strengths
4. **Seamless Switching**: Automatically switches models without interrupting the conversation

## 📊 Task Detection Examples

| Question Type | Example Questions | Selected Model |
|---------------|-------------------|----------------|
| **Math** | "What is 15% of 250?", "Calculate the area", "Solve this equation" | deepseek-r1:7b |
| **Coding** | "Write a Python function", "Debug this code", "Create an algorithm" | deepseek-r1:7b |
| **Creative** | "Write a story", "Create a poem", "Brainstorm ideas" | gemma3:latest |
| **Research** | "Research climate change", "Explain quantum physics", "Analyze this topic" | llama3:latest |
| **Conversation** | "Hello!", "How are you?", "What's the weather?" | mistral:latest |

## 🔧 Configuration

The system uses the following models configured in `src/config/settings.py`:

```python
AVAILABLE_MODELS = [
    "mistral:latest",
    "deepseek-r1:7b", 
    "gemma3:latest",
    "llama3:latest"
]
```

## 📝 Demo

Run the demo to see how model selection works:
```bash
python demo_intelligent_selection.py
```

This will show you how different questions are analyzed and which models are selected.

## 🛠️ Requirements

- Python 3.8+
- Ollama running locally
- Required models installed in Ollama
- Dependencies from requirements.txt

## 📁 Files Structure

```
chatBot/
├── chatbot_intelligent.py          # Main intelligent chatbot
├── chatbot_minimal.py              # Original simple chatbot
├── demo_intelligent_selection.py   # Demo script
├── src/
│   ├── intelligent/
│   │   └── model_selector.py       # Core model selection logic
│   ├── config/
│   │   └── settings.py             # Configuration
│   └── tools/
│       ├── __init__.py
│       ├── calculator.py
│       └── web_search.py
└── README_intelligent.md           # This file
```

## 🎯 Benefits

- **Optimized Performance**: Each task gets the best-suited model
- **Cost Efficiency**: Uses appropriate models for different complexity levels
- **Better Results**: Specialized models provide higher quality responses for their domains
- **User Experience**: Seamless experience without manual model selection

## 🔮 Future Enhancements

- Learning from user feedback to improve model selection
- Support for more models and task types
- Context-aware model selection for multi-turn conversations
- Performance metrics and analytics
