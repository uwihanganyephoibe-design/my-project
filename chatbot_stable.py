import logging
import argparse
import sys
import time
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

class StableChatBot:
    def __init__(self, model_name=None):
        self.model_name = model_name or settings.PRIMARY_MODEL
        self.conversation_history = []
        
        # Initialize tools with error handling
        try:
            self.web_search = WebSearchTool()
            print("✓ Web search initialized")
        except Exception as e:
            print(f"⚠ Web search not available: {e}")
            self.web_search = None
        
        try:
            self.calculator = CalculatorTool()
            print("✓ Calculator initialized")
        except Exception as e:
            print(f"⚠ Calculator not available: {e}")
            self.calculator = None
        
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
        
        # Initialize LLM
        try:
            self.llm = OllamaLLM(
                model=self.model_name,
                base_url=settings.OLLAMA_BASE_URL,
                temperature=0.7,
                num_ctx=2048,
                timeout=60  # Add timeout to prevent hanging
            )
            print(f"✓ ChatBot ready with model: {self.model_name}")
        except Exception as e:
            print(f"❌ Failed to initialize LLM: {e}")
            sys.exit(1)
    
    def _use_calculator(self, message):
        """Use calculator tool"""
        if not self.calculator:
            return None
        
        try:
            import re
            # Extract mathematical expression
            expression = message.lower()
            expression = expression.replace('what is', '').replace('calculate', '').replace('?', '').strip()
            
            # Check if it contains math operators and numbers
            if re.search(r'[\d\+\-\*\/]', expression):
                result = self.calculator.calculate(expression)
                if result is not None:
                    return f"📊 {expression} = {result}"
            return None
        except Exception as e:
            logger.error(f"Calculator error: {e}")
            return None
    
    def _use_web_search(self, message):
        """Use web search tool"""
        if not self.web_search:
            return None
        
        try:
            print("  → Searching the web...")
            results = self.web_search.search(message, max_results=2)
            
            if results and len(results) > 0:
                # Format results simply
                search_text = "Web search results:\n\n"
                for i, result in enumerate(results[:2], 1):
                    search_text += f"{i}. {result.get('title', 'No title')}\n"
                    search_text += f"   {result.get('body', 'No description')[:200]}\n"
                    search_text += f"   Source: {result.get('href', 'No URL')}\n\n"
                
                # Create a prompt for the AI to summarize
                prompt = f"""Based on the following web search results, answer the user's question: "{message}"

{search_text}

Provide a clear, concise answer based on this information. If the information doesn't fully answer the question, say so."""
                
                print("  → Generating response...")
                response = self.llm.invoke(prompt)
                return response
            else:
                return None
        except Exception as e:
            logger.error(f"Web search error: {e}")
            return f"Sorry, I couldn't perform the web search. Error: {str(e)}"
    
    def _use_knowledge_base(self, message):
        """Search knowledge base"""
        if not self.vector_db:
            return None
        
        try:
            print("  → Searching knowledge base...")
            context = self.vector_db.get_relevant_context(message, k=2)
            if context and context.strip():
                prompt = f"""Based on the following information from the knowledge base, answer: {message}

Information:
{context}

Provide a helpful answer based on this information:"""
                
                response = self.llm.invoke(prompt)
                return response
            return None
        except Exception as e:
            logger.error(f"Knowledge base error: {e}")
            return None
    
    def _regular_chat(self, message):
        """Regular conversation"""
        # Keep last 6 exchanges for context
        context = "\n".join(self.conversation_history[-6:])
        
        prompt = f"""You are a helpful AI assistant. Previous conversation:
{context}

Human: {message}
AI: """
        
        try:
            response = self.llm.invoke(prompt)
            return response
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return f"I encountered an error: {str(e)}"
    
    def chat(self, message):
        """Main chat function"""
        try:
            # Add to history
            self.conversation_history.append(f"Human: {message}")
            
            # Check for calculator (fastest)
            if self.calculator and any(op in message for op in ['+', '-', '*', '/']) and any(c.isdigit() for c in message):
                print("🔢 Using calculator...")
                result = self._use_calculator(message)
                if result:
                    self.conversation_history.append(f"AI: {result}")
                    return result
            
            # Check for web search
            search_words = ['search', 'find', 'weather', 'news', 'latest', 'current', 'today', 'recent', 'google']
            if self.web_search and any(word in message.lower() for word in search_words):
                print("🌐 Using web search...")
                result = self._use_web_search(message)
                if result:
                    self.conversation_history.append(f"AI: {result}")
                    return result
                else:
                    print("  → Web search returned no results, falling back to regular chat")
            
            # Check knowledge base
            if self.vector_db:
                print("📚 Checking knowledge base...")
                result = self._use_knowledge_base(message)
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
            error_msg = f"Sorry, I encountered an error: {str(e)}"
            self.conversation_history.append(f"AI: {error_msg}")
            return error_msg
    
    def clear_history(self):
        """Clear conversation history"""
        self.conversation_history = []
        return "✓ Conversation history cleared"
    
    def add_pdf(self, file_path):
        """Add PDF to knowledge base"""
        if not self.vector_db:
            return "Knowledge base not available"
        
        try:
            success = self.vector_db.add_pdf(file_path)
            if success:
                return f"✅ Successfully added {file_path} to knowledge base"
            return f"❌ Failed to add {file_path}"
        except Exception as e:
            return f"❌ Error adding PDF: {str(e)}"
    
    def add_text(self, file_path):
        """Add text file to knowledge base"""
        if not self.vector_db:
            return "Knowledge base not available"
        
        try:
            success = self.vector_db.add_text_file(file_path)
            if success:
                return f"✅ Successfully added {file_path} to knowledge base"
            return f"❌ Failed to add {file_path}"
        except Exception as e:
            return f"❌ Error adding text file: {str(e)}"

def interactive_mode(chatbot):
    """Run interactive mode"""
    print("\n" + "="*60)
    print("🤖 AI ChatBot - Interactive Mode")
    print("="*60)
    print("Commands:")
    print("  /clear     - Clear conversation history")
    print("  /addpdf    - Add PDF to knowledge base (usage: /addpdf filename.pdf)")
    print("  /addtxt    - Add text file to knowledge base (usage: /addtxt filename.txt)")
    print("  /help      - Show this help")
    print("  /quit      - Exit the chatbot")
    print("\nExamples:")
    print("  • Calculate: What is 25 * 4?")
    print("  • Search: Search for latest AI news")
    print("  • Chat: Hello, how are you?")
    print("="*60 + "\n")
    
    while True:
        try:
            user_input = input("👤 You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.lower() == '/quit':
                print("👋 Goodbye!")
                break
            
            if user_input.lower() == '/clear':
                print(chatbot.clear_history())
                continue
            
            if user_input.lower() == '/help':
                print("\nCommands: /clear, /addpdf <file>, /addtxt <file>, /quit")
                continue
            
            if user_input.startswith('/addpdf'):
                parts = user_input.split()
                if len(parts) > 1:
                    print(chatbot.add_pdf(parts[1]))
                else:
                    print("Usage: /addpdf filename.pdf")
                continue
            
            if user_input.startswith('/addtxt'):
                parts = user_input.split()
                if len(parts) > 1:
                    print(chatbot.add_text(parts[1]))
                else:
                    print("Usage: /addtxt filename.txt")
                continue
            
            # Process the message
            print("🤖 AI: ", end="", flush=True)
            response = chatbot.chat(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

def main():
    parser = argparse.ArgumentParser(description="AI ChatBot with Tools")
    parser.add_argument("--query", help="Single query mode")
    parser.add_argument("--add-pdf", help="Add PDF to knowledge base")
    parser.add_argument("--add-text", help="Add text file to knowledge base")
    parser.add_argument("--model", help="Specify Ollama model")
    
    args = parser.parse_args()
    
    # Create chatbot instance
    print("\nInitializing ChatBot...")
    chatbot = StableChatBot(model_name=args.model)
    
    # Handle file addition
    if args.add_pdf:
        print(chatbot.add_pdf(args.add_pdf))
        return
    
    if args.add_text:
        print(chatbot.add_text(args.add_text))
        return
    
    # Handle single query
    if args.query:
        print(f"\n👤 Query: {args.query}")
        print("🤖 Answer: ", end="", flush=True)
        response = chatbot.chat(args.query)
        print(response)
        return
    
    # Interactive mode
    interactive_mode(chatbot)

if __name__ == "__main__":
    main()