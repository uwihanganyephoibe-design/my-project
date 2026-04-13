import gradio as gr
import ollama
from datetime import datetime
import re

# Define REAL tools that work
def get_current_time():
    """Get real current time"""
    return datetime.now().strftime('%Y-%m-%d %H:%M:%S')

def calculate(expression):
    """Simple calculator"""
    try:
        # Only allow numbers and basic math operators (security)
        if re.match(r'^[\d\s\+\-\*\/\(\)\.]+$', expression):
            result = eval(expression)
            return f"{expression} = {result}"
        else:
            return "Please use simple math like: 2+2, 10*5, 100/4"
    except:
        return "Could not calculate. Try: 5+3 or 10*2"

def chat_with_tools(message, history):
    message_lower = message.lower()
    
    # Check if user wants current time
    if any(word in message_lower for word in ['time', 'current time', 'what time', 'clock']):
        return f"🕐 {get_current_time()}"
    
    # Check if user wants math calculation
    elif any(word in message_lower for word in ['calculate', 'what is', '=']):
        # Extract numbers and operators
        numbers = re.findall(r'[\d\.]+', message)
        operators = re.findall(r'[\+\-\*\/]', message)
        if numbers and operators:
            expression = ''.join([numbers[0]] + [op + num for op, num in zip(operators, numbers[1:])])
            return calculate(expression)
        else:
            return "Please ask like: 'Calculate 5+3' or 'What is 10*5?'"
    
    # For regular questions, use Ollama
    else:
        try:
            response = ollama.chat(
                model='tinyllama',  # Fast for regular chat
                messages=[{'role': 'user', 'content': message}],
                options={'num_predict': 200}
            )
            return response['message']['content']
        except Exception as e:
            return f"Error: {str(e)}"

# Create web interface
gr.ChatInterface(
    fn=chat_with_tools,
    title="AI with REAL Tools - Time & Calculator",
    description="""
    **Working Tools:**
    - 🕐 Ask "What time is it?" - Gets REAL current time
    - 🧮 Ask "Calculate 25*4" - Does REAL math
    - 💬 Other questions answered by AI
    
    **Examples:**
    - "What time is it right now?"
    - "Calculate 15 + 30"
    - "What is 100 divided by 4?"
    - "Hello, how are you?"
    """
).launch()