#!/usr/bin/env python3
"""
Demo script to showcase intelligent model selection
"""

from src.intelligent.model_selector import IntelligentModelSelector

def demo_model_selection():
    selector = IntelligentModelSelector()
    
    # Test questions for different scenarios
    test_questions = [
        {
            "question": "What is 15% of 250?",
            "expected_task": "math",
            "expected_model": "deepseek-r1:7b"
        },
        {
            "question": "Write a Python function to sort a list of numbers",
            "expected_task": "coding",
            "expected_model": "deepseek-r1:7b"
        },
        {
            "question": "Create a short story about a robot discovering emotions",
            "expected_task": "creative",
            "expected_model": "gemma3:latest"
        },
        {
            "question": "Research and explain the impact of climate change on ocean ecosystems",
            "expected_task": "research",
            "expected_model": "llama3:latest"
        },
        {
            "question": "Hello! How are you today?",
            "expected_task": "conversation",
            "expected_model": "mistral:latest"
        },
        {
            "question": "What's the weather like?",
            "expected_task": "conversation",
            "expected_model": "mistral:latest"
        }
    ]
    
    print("🤖 Intelligent Model Selection Demo")
    print("=" * 50)
    
    for i, test in enumerate(test_questions, 1):
        question = test["question"]
        expected_task = test["expected_task"]
        expected_model = test["expected_model"]
        
        print(f"\n{i}. Question: {question}")
        print("-" * 40)
        
        # Get analysis
        scores = selector.analyze_question(question)
        selected_model = selector.select_best_model(question)
        reasoning = selector.get_model_reasoning(question, selected_model)
        
        print(f"📊 Task Analysis:")
        for task, score in scores.items():
            if score > 0:
                print(f"   {task}: {score}")
        
        print(f"\n🎯 Selected Model: {selected_model}")
        print(f"✅ Expected: {expected_model}")
        print(f"{'✅ CORRECT' if selected_model == expected_model else '❌ DIFFERENT'}")
        
        print(f"\n💭 Reasoning:")
        print(f"   {reasoning}")
    
    print("\n" + "=" * 50)
    print("Demo completed!")

if __name__ == "__main__":
    demo_model_selection()
