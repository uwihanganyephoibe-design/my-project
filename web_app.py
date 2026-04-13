import gradio as gr
import ollama

def chat(message, history):
    response = ollama.chat(model='mistral:latest', messages=[{'role': 'user', 'content': message}])
    return response['message']['content']

gr.ChatInterface(fn=chat).launch(share=True)
