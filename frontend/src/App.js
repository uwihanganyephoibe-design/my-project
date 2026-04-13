import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import './App.css';

const ChatApp = () => {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');
  const [loading, setLoading] = useState(false);
  const [toolsUsed, setToolsUsed] = useState([]);
  const [currentModel, setCurrentModel] = useState('mistral:latest');
  const [autoSelect, setAutoSelect] = useState(true);
  const messagesEndRef = useRef(null);

  const API_URL = 'http://localhost:3000';

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const sendMessage = async () => {
    if (!input.trim()) return;

    const userMessage = { 
      role: 'user', 
      content: input, 
      timestamp: new Date() 
    };
    setMessages(prev => [...prev, userMessage]);
    const userInput = input;
    setInput('');
    setLoading(true);

    try {
      const response = await axios.post(`${API_URL}/chat`, { 
        message: userInput,
        autoSelectModel: autoSelect
      });

      const assistantMessage = {
        role: 'assistant',
        content: response.data.response,
        toolsUsed: response.data.usedTools || [],
        modelUsed: response.data.modelUsed,
        timestamp: new Date()
      };
      
      setMessages(prev => [...prev, assistantMessage]);
      setToolsUsed(response.data.usedTools || []);
      
      if (response.data.modelUsed) {
        setCurrentModel(response.data.modelUsed);
      }

    } catch (error) {
      console.error('Chat error:', error);
      const errorMessage = {
        role: 'assistant',
        content: 'Sorry, I encountered an error. Please try again.',
        isError: true,
        timestamp: new Date()
      };
      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setLoading(false);
    }
  };

  const clearHistory = async () => {
    try {
      await axios.delete(`${API_URL}/history`);
      setMessages([]);
      setToolsUsed([]);
    } catch (error) {
      console.error('Error clearing history:', error);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const getModelBadge = (model) => {
    const modelColors = {
      'mistral:latest': '#667eea',
      'deepseek-r1:7b': '#f59e0b',
      'gemma3:latest': '#10b981',
      'llama3:latest': '#ef4444'
    };
    
    return {
      backgroundColor: modelColors[model] || '#6b7280',
      color: 'white'
    };
  };

  return (
    <div className="chat-container">
      <div className="chat-header">
        <h2>🤖 AI Assistant with Intelligent Model Selection</h2>
        <button onClick={clearHistory} className="clear-btn">
          🗑️ Clear History
        </button>
      </div>

      <div className="model-info">
        <strong>Current Model:</strong> {currentModel} | 
        <strong> Auto-Select:</strong> {autoSelect ? '✅ Enabled' : '❌ Disabled'}
      </div>

      <div className="messages-container">
        {messages.length === 0 && (
          <div style={{ 
            textAlign: 'center', 
            color: '#666', 
            padding: '2rem',
            fontStyle: 'italic'
          }}>
            👋 Start a conversation! I'll automatically select the best AI model for your questions.
          </div>
        )}
        
        {messages.map((msg, idx) => (
          <div key={idx} className={`message ${msg.role}`}>
            <div className="message-header">
              <strong>{msg.role === 'user' ? '👤 You' : '🤖 AI Assistant'}</strong>
              <small>{msg.timestamp.toLocaleTimeString()}</small>
            </div>
            <div className="message-content">{msg.content}</div>
            
            {msg.modelUsed && (
              <div className="tools-badge" style={getModelBadge(msg.modelUsed)}>
                🧠 Model: {msg.modelUsed}
              </div>
            )}
            
            {msg.toolsUsed && msg.toolsUsed.length > 0 && (
              <div className="tools-badge">
                🛠️ Tools used: {msg.toolsUsed.join(', ')}
              </div>
            )}
          </div>
        ))}
        
        {loading && (
          <div className="loading-indicator">
            🤔 AI is thinking...
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <div className="input-container">
        <textarea
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyPress={handleKeyPress}
          placeholder="Ask me anything! I'll automatically choose the best AI model for your question..."
          rows="3"
          disabled={loading}
        />
        <button onClick={sendMessage} disabled={loading || !input.trim()}>
          {loading ? '⏳' : '📤'} Send
        </button>
      </div>
    </div>
  );
};

export default ChatApp;
