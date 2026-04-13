import gradio as gr
import ollama

def chat(message, history):
    try:
        # Use TinyLlama for speed
        response = ollama.chat(
            model='tinyllama',
            messages=[{'role': 'user', 'content': message}],
            options={
                'num_predict': 300,
                'num_ctx': 1024,
                'temperature': 0.7
            }
        )
        
        return response['message']['content']
            
    except Exception as e:
        return f'Error: {str(e)}'

# Launch with a helpful disclaimer
gr.ChatInterface(
    fn=chat,
    title="🚀 Fast AI Assistant - TinyLlama",
    description="""**Fast responses in 5-10 seconds!**

⚠️ **Note:** I respond quickly but may make mistakes on facts. 
For important information, please verify with Google or Wikipedia.

**Best for:** Creative writing, brainstorming, casual chat, ideas
**Not great for:** Exact facts, definitions, historical dates""",
    theme="soft"
).launch(share=False)