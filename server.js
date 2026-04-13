const express = require('express');
const cors = require('cors');
const { spawn } = require('child_process');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

// Middleware
app.use(cors());
app.use(express.json());

// Store conversation history (in production, use a proper database)
let conversationHistory = [];

// Helper function to run Python chatbot
async function runChatbot(message, autoSelectModel = true, preferredModel = null) {
  return new Promise((resolve, reject) => {
    const pythonScript = path.join(__dirname, 'chatbot_intelligent.py');
    
    let args = ['--query', message];
    if (!autoSelectModel) {
      args.push('--no-auto');
    }
    if (preferredModel) {
      args.push('--model', preferredModel);
    }
    
    const pythonProcess = spawn('python', [pythonScript, ...args]);
    
    let output = '';
    let errorOutput = '';
    
    pythonProcess.stdout.on('data', (data) => {
      output += data.toString();
    });
    
    pythonProcess.stderr.on('data', (data) => {
      errorOutput += data.toString();
    });
    
    pythonProcess.on('close', (code) => {
      if (code === 0) {
        // Parse the output to extract response and model info
        const lines = output.split('\n');
        let response = '';
        let modelUsed = null;
        let toolsUsed = [];
        
        for (const line of lines) {
          if (line.startsWith('Answer:')) {
            response = line.replace('Answer:', '').trim();
          } else if (line.includes('Switching to')) {
            const match = line.match(/Switching to ([^\s]+)/);
            if (match) {
              modelUsed = match[1];
            }
          } else if (line.includes('Model Switch]')) {
            const match = line.match(/Selected ([^\s]+)/);
            if (match) {
              modelUsed = match[1];
            }
          }
        }
        
        // Check for tool usage in response
        if (response.includes('Based on web search')) {
          toolsUsed.push('web_search');
        }
        if (response.includes('=')) {
          toolsUsed.push('calculator');
        }
        
        resolve({
          response: response || output.trim(),
          modelUsed: modelUsed || 'mistral:latest',
          toolsUsed: toolsUsed
        });
      } else {
        reject(new Error(`Python script exited with code ${code}: ${errorOutput}`));
      }
    });
    
    pythonProcess.on('error', (error) => {
      reject(new Error(`Failed to start Python process: ${error.message}`));
    });
  });
}

// Routes
app.post('/chat', async (req, res) => {
  try {
    const { message, autoSelectModel = true, preferredModel } = req.body;
    
    if (!message) {
      return res.status(400).json({ error: 'Message is required' });
    }
    
    // Add user message to history
    conversationHistory.push({
      role: 'user',
      content: message,
      timestamp: new Date().toISOString()
    });
    
    // Get response from chatbot
    const botResponse = await runChatbot(message, autoSelectModel, preferredModel);
    
    // Add assistant response to history
    conversationHistory.push({
      role: 'assistant',
      content: botResponse.response,
      modelUsed: botResponse.modelUsed,
      toolsUsed: botResponse.toolsUsed,
      timestamp: new Date().toISOString()
    });
    
    // Send response
    res.json({
      response: botResponse.response,
      modelUsed: botResponse.modelUsed,
      usedTools: botResponse.toolsUsed
    });
    
  } catch (error) {
    console.error('Chat error:', error);
    res.status(500).json({ 
      error: 'Failed to process message',
      details: error.message 
    });
  }
});

app.get('/history', (req, res) => {
  res.json({
    messageCount: conversationHistory.length,
    messages: conversationHistory
  });
});

app.delete('/history', (req, res) => {
  conversationHistory = [];
  res.json({ message: 'History cleared successfully' });
});

app.get('/models', async (req, res) => {
  try {
    const { spawn } = require('child_process');
    const pythonScript = path.join(__dirname, 'chatbot_intelligent.py');
    
    const pythonProcess = spawn('python', [pythonScript, '--list-models']);
    
    let output = '';
    
    pythonProcess.stdout.on('data', (data) => {
      output += data.toString();
    });
    
    pythonProcess.on('close', (code) => {
      if (code === 0) {
        res.json({ output: output });
      } else {
        res.status(500).json({ error: 'Failed to get models' });
      }
    });
    
  } catch (error) {
    res.status(500).json({ error: 'Failed to get models' });
  }
});

app.get('/health', (req, res) => {
  res.json({ 
    status: 'healthy', 
    timestamp: new Date().toISOString(),
    messageCount: conversationHistory.length
  });
});

// Start server
app.listen(PORT, () => {
  console.log(`🚀 ChatBot server running on http://localhost:${PORT}`);
  console.log(`📊 Health check: http://localhost:${PORT}/health`);
  console.log(`💬 Chat endpoint: http://localhost:${PORT}/chat`);
  console.log(`📜 History: http://localhost:${PORT}/history`);
  console.log(`🤖 Models: http://localhost:${PORT}/models`);
});

// Graceful shutdown
process.on('SIGINT', () => {
  console.log('\n👋 Shutting down server...');
  process.exit(0);
});

module.exports = app;
