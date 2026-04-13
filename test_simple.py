from langchain_ollama import OllamaLLM

print("Testing Ollama connection...")

try:
    llm = OllamaLLM(
        model="mistral:latest", 
        base_url="http://localhost:11434",
        temperature=0.7
    )
    response = llm.invoke("Say 'Hello, I am working!'")
    print(f"✓ Success! Response: {response}")
    print("\nOllama is working correctly!")
except Exception as e:
    print(f"✗ Error: {e}")
    print("\nTroubleshooting:")
    print("1. Make sure Ollama is running (you have ollama.exe in tasklist)")
    print("2. Check if model is pulled: run 'ollama list' in another CMD")
    print("3. If model not present, run: ollama pull mistral:latest")