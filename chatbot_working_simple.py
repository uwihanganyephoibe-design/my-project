import argparse
from langchain_ollama import OllamaLLM
from src.config.settings import settings
from src.tools import CalculatorTool

class SimpleWorkingBot:
    def __init__(self, model_name=None):
        self.model_name = model_name or settings.PRIMARY_MODEL
        self.calculator = CalculatorTool()
        
        print(f"Loading model {self.model_name}...")
        self.llm = OllamaLLM(
            model=self.model_name,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.7
        )
        print("✓ Ready!\n")
    
    def chat(self, message):
        # Check for calculator first
        if any(op in message for op in ['+', '-', '*', '/']) and any(c.isdigit() for c in message):
            try:
                # Extract the math expression
                expression = message.replace('what is', '').replace('calculate', '').replace('?', '').strip()
                result = self.calculator.calculate(expression)
                if result is not None:
                    return f"📊 {expression} = {result}"
            except Exception as e:
                print(f"Calculator error: {e}")
        
        # Regular chat
        try:
            # Simple prompt without history
            response = self.llm.invoke(message)
            return response
        except Exception as e:
            return f"Error: {str(e)}"

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", help="Single query")
    args = parser.parse_args()
    
    bot = SimpleWorkingBot()
    
    if args.query:
        print(f"\nQuestion: {args.query}")
        print("\nAnswer:", bot.chat(args.query))
    else:
        print("Interactive Mode (type 'quit' to exit)")
        print("-" * 40)
        while True:
            try:
                user_input = input("\nYou: ").strip()
                if user_input.lower() == 'quit':
                    break
                if user_input:
                    print("\nAI:", bot.chat(user_input))
            except KeyboardInterrupt:
                print("\n\nGoodbye!")
                break

if __name__ == "__main__":
    main()