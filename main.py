import sys
import argparse
from src.config.settings import settings
from src.agents.chat_agent import ChatAgent

def interactive_chat(agent):
    print("\n" + "="*50)
    print("AI ChatBot with Tool Calling")
    print("="*50)
    print(f"Model: {agent.model_name}")
    print("Commands: /clear, /addpdf <file>, /addtxt <file>, /quit")
    print("="*50 + "\n")
    
    while True:
        try:
            user_input = input("\nYou: ").strip()
            if not user_input:
                continue
            
            if user_input.startswith('/'):
                parts = user_input.split()
                cmd = parts[0].lower()
                
                if cmd == '/quit':
                    print("Goodbye!")
                    break
                elif cmd == '/clear':
                    agent.clear_conversation()
                    print("History cleared.")
                    continue
                elif cmd == '/addpdf' and len(parts) > 1:
                    print(agent.add_to_knowledge_base(parts[1], "pdf"))
                    continue
                elif cmd == '/addtxt' and len(parts) > 1:
                    print(agent.add_to_knowledge_base(parts[1], "text"))
                    continue
                else:
                    print("Unknown command")
                    continue
            
            print("\nAI: ", end="", flush=True)
            response = agent.chat(user_input)
            print(response)
            
        except KeyboardInterrupt:
            print("\nGoodbye!")
            break
        except Exception as e:
            print(f"\nError: {e}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--query", help="Single query mode")
    parser.add_argument("--add-pdf", help="Add PDF to knowledge base")
    parser.add_argument("--add-text", help="Add text file to knowledge base")
    args = parser.parse_args()
    
    agent = ChatAgent()
    
    if args.add_pdf:
        print(agent.add_to_knowledge_base(args.add_pdf, "pdf"))
        return
    if args.add_text:
        print(agent.add_to_knowledge_base(args.add_text, "text"))
        return
    if args.query:
        print(agent.chat(args.query))
        return
    
    interactive_chat(agent)

if __name__ == "__main__":
    main()