// test-client.js - Simple test client for your backend
const axios = require('axios');

const API_URL = 'http://localhost:3000';

async function testChat() {
  try {
    console.log('🤖 Testing AI ChatBot with Intelligent Model Selection\n');

    // Test 1: Math question (should select deepseek-r1:7b)
    console.log('=== Test 1: Math Question ===');
    let response = await axios.post(`${API_URL}/chat`, {
      message: "What is 15% of 250?",
      autoSelectModel: true
    });
    console.log('Question: What is 15% of 250?');
    console.log('Response:', response.data.response);
    console.log('Model Used:', response.data.modelUsed);
    console.log('Tools used:', response.data.usedTools);

    // Test 2: Coding question (should select deepseek-r1:7b)
    console.log('\n=== Test 2: Coding Question ===');
    response = await axios.post(`${API_URL}/chat`, {
      message: "Write a Python function to sort a list of numbers",
      autoSelectModel: true
    });
    console.log('Question: Write a Python function to sort a list of numbers');
    console.log('Response:', response.data.response);
    console.log('Model Used:', response.data.modelUsed);
    console.log('Tools used:', response.data.usedTools);

    // Test 3: Creative question (should select gemma3:latest)
    console.log('\n=== Test 3: Creative Question ===');
    response = await axios.post(`${API_URL}/chat`, {
      message: "Write a short story about a robot discovering emotions",
      autoSelectModel: true
    });
    console.log('Question: Write a short story about a robot discovering emotions');
    console.log('Response:', response.data.response);
    console.log('Model Used:', response.data.modelUsed);
    console.log('Tools used:', response.data.usedTools);

    // Test 4: Research question (should select llama3:latest)
    console.log('\n=== Test 4: Research Question ===');
    response = await axios.post(`${API_URL}/chat`, {
      message: "Research and explain the impact of climate change on ocean ecosystems",
      autoSelectModel: true
    });
    console.log('Question: Research and explain the impact of climate change on ocean ecosystems');
    console.log('Response:', response.data.response);
    console.log('Model Used:', response.data.modelUsed);
    console.log('Tools used:', response.data.usedTools);

    // Test 5: Conversation (should select mistral:latest)
    console.log('\n=== Test 5: Conversation ===');
    response = await axios.post(`${API_URL}/chat`, {
      message: "Hello! How are you today?",
      autoSelectModel: true
    });
    console.log('Question: Hello! How are you today?');
    console.log('Response:', response.data.response);
    console.log('Model Used:', response.data.modelUsed);
    console.log('Tools used:', response.data.usedTools);

    // Test 6: Calculator tool
    console.log('\n=== Test 6: Calculator Tool ===');
    response = await axios.post(`${API_URL}/chat`, {
      message: "Calculate 25 * 4",
      autoSelectModel: true
    });
    console.log('Question: Calculate 25 * 4');
    console.log('Response:', response.data.response);
    console.log('Model Used:', response.data.modelUsed);
    console.log('Tools used:', response.data.usedTools);

    // Test 7: Web search
    console.log('\n=== Test 7: Web Search ===');
    response = await axios.post(`${API_URL}/chat`, {
      message: "Search for latest AI news",
      autoSelectModel: true
    });
    console.log('Question: Search for latest AI news');
    console.log('Response:', response.data.response);
    console.log('Model Used:', response.data.modelUsed);
    console.log('Tools used:', response.data.usedTools);

    // View conversation history
    console.log('\n=== Conversation History ===');
    const history = await axios.get(`${API_URL}/history`);
    console.log(`Total messages: ${history.data.messageCount}`);
    console.log('Last few messages:');
    history.data.messages.slice(-3).forEach((msg, idx) => {
      console.log(`${idx + 1}. [${msg.role}] ${msg.content.substring(0, 100)}...`);
    });

  } catch (error) {
    console.error('❌ Error:', error.response?.data || error.message);
    if (error.code === 'ECONNREFUSED') {
      console.log('\n💡 Make sure your backend server is running on http://localhost:3000');
    }
  }
}

// Test model selection specifically
async function testModelSelection() {
  console.log('\n🧠 Testing Model Selection Logic\n');
  
  const testCases = [
    { question: "What is 15% of 250?", expected: "deepseek-r1:7b", type: "Math" },
    { question: "Write a Python function", expected: "deepseek-r1:7b", type: "Coding" },
    { question: "Create a short story", expected: "gemma3:latest", type: "Creative" },
    { question: "Research climate change", expected: "llama3:latest", type: "Research" },
    { question: "Hello how are you?", expected: "mistral:latest", type: "Conversation" }
  ];

  for (const testCase of testCases) {
    try {
      const response = await axios.post(`${API_URL}/chat`, {
        message: testCase.question,
        autoSelectModel: true
      });
      
      const modelUsed = response.data.modelUsed;
      const correct = modelUsed === testCase.expected;
      
      console.log(`${correct ? '✅' : '❌'} ${testCase.type}: "${testCase.question}"`);
      console.log(`   Expected: ${testCase.expected}, Got: ${modelUsed}`);
      
    } catch (error) {
      console.log(`❌ ${testCase.type}: "${testCase.question}" - Error: ${error.message}`);
    }
  }
}

// Run tests
async function runAllTests() {
  await testChat();
  await testModelSelection();
  console.log('\n🎉 Testing completed!');
}

// Check if this file is being run directly
if (require.main === module) {
  runAllTests();
}

module.exports = { testChat, testModelSelection };
