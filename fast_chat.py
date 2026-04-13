
import gradio as gr
import ollama

def chat(message, history):
    try:
        response = ollama.chat(
            model='mistral:latest',
            messages=[{'role': 'user', 'content': message}],
            options={
                'num_predict': 256,
                'num_ctx': 1024,
                'temperature': 0.7
            }
        )
        return response['message']['content']
    except Exception as e:
        return f'Error: {str(e)}'

gr.ChatInterface(fn=chat).launch()