import argparse
from langchain_ollama import OllamaLLM
from src.config.settings import settings
from src.tools import WebSearchTool, CalculatorTool
from src.intelligent.model_selector import IntelligentModelSelector

class IntelligentChatBot:
    def __init__(self, auto_select_model=True, preferred_model=None):
        self.auto_select_model = auto_select_model
        self.preferred_model = preferred_model
        self.model_selector = IntelligentModelSelector()
        self.web_search = WebSearchTool()
        self.calculator = CalculatorTool()
        
        # Initialize with default model
        self.current_model = preferred_model or settings.PRIMARY_MODEL
        self.llm = self._initialize_llm(self.current_model)
        
        print(f"Intelligent ChatBot initialized with {self.current_model}")
        if auto_select_model:
            print("Auto model selection: ENABLED")
        print("Ready!\n")
    
    def _initialize_llm(self, model_name):
        """Initialize LLM with specified model"""
        print(f"Switching to {model_name}...")
        return OllamaLLM(
            model=model_name,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.7,
            num_ctx=2048
        )
    
    def _switch_model_if_needed(self, message):
        """Switch to a better model if auto-selection is enabled"""
        if not self.auto_select_model:
            return
        
        suggested_model = self.model_selector.select_best_model(message)
        
        if suggested_model != self.current_model:
            reasoning = self.model_selector.get_model_reasoning(message, suggested_model)
            print(f"\n🤖 [Model Switch] {reasoning}")
            
            self.current_model = suggested_model
            self.llm = self._initialize_llm(self.current_model)
    
    def chat(self, message, show_reasoning=False):
        """Process user message and return response"""
        # Switch to optimal model if needed
        self._switch_model_if_needed(message)
        
        # Check for calculator
        if any(op in message for op in ['+', '-', '*', '/']) and any(c.isdigit() for c in message):
            try:
                expression = message.replace('what is', '').replace('calculate', '').replace('?', '').strip()
                result = self.calculator.calculate(expression)
                if result is not None:
                    return f"{expression} = {result}"
            except:
                pass
        
        # Check for web search
        if any(word in message.lower() for word in ['search', 'find', 'news', 'latest']):
            try:
                results = self.web_search.search(message, max_results=2)
                if results:
                    answer = f"Based on web search:\n\n"
                    for r in results[:2]:
                        answer += f"• {r['title']}\n"
                        answer += f"  {r['body'][:150]}...\n"
                        answer += f"  Source: {r['href']}\n\n"
                    return answer
            except Exception as e:
                return f"Web search error: {e}"
        
        # Get response from current model
        try:
            response = self.llm.invoke(message)
            
            if show_reasoning:
                model_info = self.model_selector.get_model_info(self.current_model)
                response = f"[Using {self.current_model} - {model_info['description']}]\n\n{response}"
            
            return response
        except Exception as e:
            return f"Error: {e}"
    
    def get_model_status(self):
        """Get current model status and capabilities"""
        model_info = self.model_selector.get_model_info(self.current_model)
        if model_info:
            return {
                "current_model": self.current_model,
                "strengths": model_info["strengths"],
                "description": model_info["description"],
                "auto_select": self.auto_select_model
            }
        return {"current_model": self.current_model, "auto_select": self.auto_select}
    
    def list_available_models(self):
        """List all available models with their capabilities"""
        models_info = []
        for model in self.model_selector.get_available_models():
            info = self.model_selector.get_model_info(model)
            if info:
                models_info.append({
                    "name": model,
                    "strengths": info["strengths"],
                    "description": info["description"],
                    "speed": info["speed"]
                })
        return models_info

def main():
    parser = argparse.ArgumentParser(description="Intelligent ChatBot with Auto Model Selection")
    parser.add_argument("--query", help="Single query")
    parser.add_argument("--no-auto", action="store_true", help="Disable automatic model selection")
    parser.add_argument("--model", help="Force specific model")
    parser.add_argument("--show-reasoning", action="store_true", help="Show model selection reasoning")
    parser.add_argument("--list-models", action="store_true", help="List available models")
    args = parser.parse_args()
    
    if args.list_models:
        bot = IntelligentChatBot()
        models = bot.list_available_models()
        print("\nAvailable Models:")
        print("-" * 50)
        for model in models:
            print(f"\n🤖 {model['name']}")
            print(f"   Description: {model['description']}")
            print(f"   Strengths: {', '.join(model['strengths'])}")
            print(f"   Speed: {model['speed']}")
        return
    
    bot = IntelligentChatBot(
        auto_select_model=not args.no_auto,
        preferred_model=args.model
    )
    
    if args.query:
        print(f"\nQuestion: {args.query}")
        print("\nAnswer:", bot.chat(args.query, args.show_reasoning))
    else:
        print("Interactive mode (type 'quit' to exit, 'status' for model info)")
        print("-" * 60)
        
        while True:
            user_input = input("\nYou: ").strip()
            if user_input.lower() == 'quit':
                break
            elif user_input.lower() == 'status':
                status = bot.get_model_status()
                print(f"\n📊 Current Model: {status['current_model']}")
                print(f"   Description: {status.get('description', 'N/A')}")
                print(f"   Strengths: {', '.join(status.get('strengths', []))}")
                print(f"   Auto Selection: {'Enabled' if status['auto_select'] else 'Disabled'}")
            elif user_input.lower() == 'models':
                models = bot.list_available_models()
                print("\nAvailable Models:")
                for model in models:
                    print(f"  • {model['name']} - {model['description']}")
            elif user_input:
                print("\nAI:", bot.chat(user_input, args.show_reasoning))

if __name__ == "__main__":
    main()
