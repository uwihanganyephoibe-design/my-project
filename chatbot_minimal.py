import argparse
from langchain_ollama import OllamaLLM
from src.config.settings import settings
from src.tools import WebSearchTool, CalculatorTool

class MinimalChatBot:
    def __init__(self, model_name=None):
        self.model_name = model_name or settings.PRIMARY_MODEL
        self.web_search = WebSearchTool()
        self.calculator = CalculatorTool()
        
        print(f"Initializing {self.model_name}...")
        self.llm = OllamaLLM(
            model=self.model_name,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.7,
            num_ctx=2048
        )
        print("Ready!\n")
    
    def chat(self, message):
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
        
        # Simple chat without history
        try:
            response = self.llm.invoke(message)
            return response
        except Exception as e:
            return f"Error: {e}"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", help="Single query")
    args = parser.parse_args()
    
    bot = MinimalChatBot()
    
    if args.query:
        print(f"\nQuestion: {args.query}")
        print("\nAnswer:", bot.chat(args.query))
    else:
        print("Interactive mode (type 'quit' to exit)")
        print("-" * 40)
        while True:
            user_input = input("\nYou: ").strip()
            if user_input.lower() == 'quit':
                break
            if user_input:
                print("\nAI:", bot.chat(user_input))

if __name__ == "__main__":
    main()