import logging
from langchain_ollama import OllamaLLM
from src.config.settings import settings
from src.vector_db.manager import VectorDBManager
from src.tools import WebSearchTool, CalculatorTool

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

class WorkingChatBot:
    def __init__(self, model_name=None):
        self.model_name = model_name or settings.PRIMARY_MODEL
        self.vector_db = VectorDBManager()
        self.web_search = WebSearchTool()
        self.calculator = CalculatorTool()
        self.conversation_history = []
        
        self.llm = OllamaLLM(
            model=self.model_name,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.7,
            num_ctx=2048
        )
        
        print(f"✓ ChatBot initialized with model: {self.model_name}")
        print(f"✓ Web search tool ready")
        print(f"✓ Calculator tool ready")
        print(f"✓ Vector database ready")
    
    def _should_use_calculator(self, message):
        """Check if message contains mathematical operations"""
        math_indicators = ['+', '-', '*', '/', 'calculate', 'what is', 'compute', 'math']
        return any(indicator in message.lower() for indicator in math_indicators) and \
               any(char.isdigit() for char in message)
    
    def _should_use_web_search(self, message):
        """Check if message requires web search"""
        search_indicators = ['search', 'find', 'weather', 'news', 'latest', 'current', 
                            'today', 'recent', 'google', 'online', 'internet']
        return any(indicator in message.lower() for indicator in search_indicators)
    
    def _should_use_knowledge_base(self, message):
        """Check if message should use knowledge base"""
        kb_indicators = ['document', 'pdf', 'knowledge', 'learn', 'information about', 
                        'tell me about', 'what is', 'explain']
        return any(indicator in message.lower() for indicator in kb_indicators)
    
    def chat(self, message):
        try:
            # Add to conversation history
            self.conversation_history.append(f"Human: {message}")
            
            # Try to use calculator first
            if self._should_use_calculator(message):
                print("🔢 Using calculator tool...")
                try:
                    # Extract numbers and operation
                    expression = message.replace('calculate', '').replace('what is', '').strip()
                    result = self.calculator.calculate(expression)
                    if result is not None:
                        response = f"📊 Calculation result: {expression} = {result}"
                        self.conversation_history.append(f"AI: {response}")
                        return response
                except Exception as e:
                    logger.error(f"Calculator error: {e}")
            
            # Try web search for current information
            if self._should_use_web_search(message):
                print("🌐 Using web search tool...")
                try:
                    results = self.web_search.search(message, max_results=3)
                    if results:
                        search_results = self.web_search.format_results(results)
                        # Get AI to summarize the results
                        prompt = f"""Based on these web search results, answer the user's question: {message}

Search Results:
{search_results}

Provide a helpful, concise answer based on this information:"""
                        
                        response = self.llm.invoke(prompt)
                        self.conversation_history.append(f"AI: {response}")
                        return response
                except Exception as e:
                    logger.error(f"Web search error: {e}")
            
            # Try knowledge base for stored documents
            if self._should_use_knowledge_base(message):
                print("📚 Searching knowledge base...")
                try:
                    context = self.vector_db.get_relevant_context(message, k=2)
                    if context and context.strip():
                        prompt = f"""Based on the following information from the knowledge base, answer the question.

Context:
{context}

Question: {message}

Provide a helpful answer based on this context:"""
                        
                        response = self.llm.invoke(prompt)
                        self.conversation_history.append(f"AI: {response}")
                        return response
                except Exception as e:
                    logger.error(f"Knowledge base error: {e}")
            
            # Regular conversation with context
            print("💬 Using AI conversation...")
            context = "\n".join(self.conversation_history[-6:])  # Last 6 exchanges
            
            prompt = f"""You are a helpful AI assistant. Use the conversation history to provide context.

Conversation history:
{context}

Human: {message}

AI: """
            
            response = self.llm.invoke(prompt)
            self.conversation_history.append(f"AI: {response}")
            return response
            
        except Exception as e:
            logger.error(f"Chat error: {e}")
            return f"Sorry, I encountered an error: {str(e)}"
    
    def add_to_knowledge_base(self, file_path, file_type="pdf"):
        """Add a file to the knowledge base"""
        if file_type == "pdf":
            success = self.vector_db.add_pdf(file_path)
        elif file_type == "text":
            success = self.vector_db.add_text_file(file_path)
        else:
            return f"Unsupported file type: {file_type}"
        
        if success:
            return f"✅ Successfully added {file_path} to knowledge base"
        else:
            return f"❌ Failed to add {file_path} to knowledge base"
    
    def clear_conversation(self):
        """Clear conversation history"""
        self.conversation_history = []
        return "✅ Conversation history cleared"

def interactive_mode():
    """Run the chatbot in interactive mode"""
    print("\n" + "="*60)
    print("🤖 AI ChatBot with Tools (Calculator, Web Search, Knowledge Base)")
    print("="*60)
    print("Commands:")
    print("  /clear     - Clear conversation history")
    print("  /addpdf    - Add PDF to knowledge base (usage: /addpdf filename.pdf)")
    print("  /addtxt    - Add text file to knowledge base (usage: /addtxt filename.txt)")
    print("  /help      - Show this help message")
    print("  /quit      - Exit the chatbot")
    print("="*60)
    
    chatbot = WorkingChatBot()
    
    while True:
        try:
            user_input = input("\n👤 You: ").strip()
            
            if not user_input:
                continue
            
            # Handle commands
            if user_input.startswith('/'):
                parts = user_input.split()
                cmd = parts[0].lower()
                
                if cmd == '/quit':
                    print("\n👋 Goodbye!")
                    break
                    
                elif cmd == '/clear':
                    print(chatbot.clear_conversation())
                    continue
                    
                elif cmd == '/help':
                    print("\nAvailable commands:")
                    print("  /clear - Clear conversation history")
                    print("  /addpdf <file> - Add PDF to knowledge base")
                    print("  /addtxt <file> - Add text file to knowledge base")
                    print("  /quit - Exit the chatbot")
                    print("\nYou can also ask me to:")
                    print("  - Calculate: 'What is 15 * 23?'")
                    print("  - Search web: 'Search for latest AI news'")
                    print("  - General questions: 'What is machine learning?'")
                    continue
                    
                elif cmd == '/addpdf' and len(parts) > 1:
                    print(chatbot.add_to_knowledge_base(parts[1], "pdf"))
                    continue
                    
                elif cmd == '/addtxt' and len(parts) > 1:
                    print(chatbot.add_to_knowledge_base(parts[1], "text"))
                    continue
                    
                else:
                    print("❌ Unknown command. Type /help for available commands.")
                    continue
            
            # Process the message
            print("\n🤖 AI: ", end="", flush=True)
            response = chatbot.chat(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")

def main():
    """Main entry point"""
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description="AI ChatBot with Tools")
    parser.add_argument("--query", help="Single query mode")
    parser.add_argument("--add-pdf", help="Add PDF to knowledge base")
    parser.add_argument("--add-text", help="Add text file to knowledge base")
    parser.add_argument("--model", help="Specify Ollama model to use")
    
    args = parser.parse_args()
    
    # Handle file addition
    if args.add_pdf:
        chatbot = WorkingChatBot(model_name=args.model)
        print(chatbot.add_to_knowledge_base(args.add_pdf, "pdf"))
        return
    
    if args.add_text:
        chatbot = WorkingChatBot(model_name=args.model)
        print(chatbot.add_to_knowledge_base(args.add_text, "text"))
        return
    
    # Single query mode
    if args.query:
        chatbot = WorkingChatBot(model_name=args.model)
        response = chatbot.chat(args.query)
        print(f"\n👤 Query: {args.query}")
        print(f"🤖 Response: {response}")
        return
    
    # Interactive mode
    interactive_mode()

if __name__ == "__main__":
    main()