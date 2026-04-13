import gradio as gr
import ollama
import wikipediaapi

# Initialize Wikipedia
wiki_wiki = wikipediaapi.Wikipedia(
    language='en',
    user_agent='MyChatBot/1.0 (student@example.com)'
)

def get_wiki_fact(question):
    try:
        # Search for relevant page
        page = wiki_wiki.page(question)
        if page.exists():
            # Get first 2 sentences of summary
            summary = page.summary
            sentences = summary.split('.')[:2]
            return '.'.join(sentences) + '.'
    except:
        pass
    return None

def chat(message, history):
    try:
        # Get TinyLlama's answer
        response = ollama.chat(
            model='tinyllama',
            messages=[{'role': 'user', 'content': message}],
            options={'num_predict': 300, 'num_ctx': 1024, 'temperature': 0.7}
        )
        
        ai_answer = response['message']['content']
        
        # Try to fact-check for factual questions
        if any(word in message.lower() for word in ['what is', 'who is', 'meaning of', 'define']):
            wiki_fact = get_wiki_fact(message)
            if wiki_fact:
                return f"{ai_answer}\n\n📚 **Wikipedia says:** {wiki_fact}"
        
        return ai_answer
            
    except Exception as e:
        return f'Error: {str(e)}'

gr.ChatInterface(fn=chat, title="AI with Wikipedia Fact-Check").launch()