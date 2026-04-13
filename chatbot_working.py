import logging
from langchain_ollama import OllamaLLM
from src.config.settings import settings
from src.tools import WebSearchTool, CalculatorTool

# Import vector db with error handling
try:
    from src.vector_db.manager import VectorDBManager
    VECTOR_DB_AVAILABLE = True
except Exception as e:
    print(f"Note: Vector DB not available: {e}")
    VECTOR_DB_AVAILABLE = False

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

class SimpleChatBot:
    def __init__(self, model_name=None):
        self.model_name = model_name or settings.PRIMARY_MODEL
        self.web_search = WebSearchTool()
        self.calculator = CalculatorTool()
        self.conversation_history = []
        
        # Initialize vector DB if available
        if VECTOR_DB_AVAILABLE:
            try:
                self.vector_db = VectorDBManager()
                print("✓ Vector database ready")
            except Exception as e:
                print(f"⚠ Vector database not available: {e}")
                self.vector_db = None
        else:
            self.vector_db = None
        
        self.llm = OllamaLLM(
            model=self.model_name,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.7,
            num_ctx=2048
        )
        
        print(f"✓ ChatBot ready with model: {self.model_name}")
        print("✓ Web search available")
        print("✓ Calculator available")
    
    def _use_calculator(self, message):
        """Use calculator tool"""
        try:
            # Extract numbers and operation
            import re
            # Look for mathematical expressions
            numbers = re.findall(r'\d+', message)
            if len(numbers) >= 2:
                # Simple expression parsing
                expression = message.lower()
                expression = expression.replace('what is', '').replace('calculate', '').replace('?', '').strip()
                
                # Try to calculate
                result = self.calculator.calculate(expression)
                if result is not None:
                    return f"📊 {expression} = {result}"
            return None
        except Exception as e:
            logger.error(f"Calculator error: {e}")
            return None
    
    def _use_web_search(self, message):
        """Use web search tool"""
        try:
            results = self.web_search.search(message, max_results=3)
            if results:
                search_results = self.web_search.format_results(results)
                # Use AI to summarize
                prompt = f"""Based on these search results, answer: {message}

Results:
{search_results}

Give a concise answer:"""
                
                response = self.llm.invoke(prompt)
                return response
            return None
        except Exception as e:
            logger.error(f"Web search error: {e}")
            return None
    
    def _regular_chat(self, message):
        """Regular conversation"""
        # Keep last 6 exchanges for context
        context = "\n".join(self.conversation_history[-6:])
        
        prompt = f"""You are a helpful AI assistant. Previous conversation:
{context}

Human: {message}
AI: """
        
        response = self.llm.invoke(prompt)
        return response
    
    def chat(self, message):
        """Main chat function"""
        try:
            # Add to history
            self.conversation_history.append(f"Human: {message}")
            
            # Check if it's a calculation
            if any(op in message for op in ['+', '-', '*', '/']) and any(c.isdigit() for c in message):
                print("🔢 Using calculator...")
                result = self._use_calculator(message)
                if result:
                    self.conversation_history.append(f"AI: {result}")
                    return result
            
            # Check if it's a web search
            search_words = ['search', 'find', 'weather', 'news', 'latest', 'current', 'today']
            if any(word in message.lower() for word in search_words):
                print("🌐 Searching web...")
                result = self._use_web_search(message)
                if result:
                    self.conversation_history.append(f"AI: {result}")
                    return result
            
            # Regular chat
            print("💬 Chatting...")
            response = self._regular_chat(message)
            self.conversation_history.append(f"AI: {response}")
            return response
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return f"Sorry, error: {str(e)}"
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        return "✓ History cleared"

def main():
    print("\n" + "="*50)
    print("🤖 AI ChatBot")
    print("="*50)
    print("Features:")
    print("  • Mathematical calculations")
    print("  • Web search")
    print("  • General conversation")
    print("\nCommands:")
    print("  /clear - Clear history")
    print("  /quit  - Exit")
    print("="*50)
    
    chatbot = SimpleChatBot()
    
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if not user_input:
                continue
            
            if user_input.lower() == '/quit':
                print("👋 Goodbye!")
                break
            
            if user_input.lower() == '/clear':
                print(chatbot.clear_history())
                continue
            
            print("🤖 AI: ", end="", flush=True)
            response = chatbot.chat(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    # Handle command line arguments
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == "--query":
        chatbot = SimpleChatBot()
        response = chatbot.chat(" ".join(sys.argv[2:]))
        print(f"\nQuery: {' '.join(sys.argv[2:])}")
        print(f"Answer: {response}")
    else:
        main()