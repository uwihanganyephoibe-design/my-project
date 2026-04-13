import logging
from langchain_ollama import OllamaLLM
from langchain_core.messages import HumanMessage, AIMessage
from langchain_core.tools import tool
from langchain.agents import AgentExecutor
from langchain.agents.format_scratchpad import format_to_openai_function_messages
from langchain.agents.output_parsers import OpenAIFunctionsAgentOutputParser
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.utils.function_calling import convert_to_openai_function

from src.config.settings import settings
from src.vector_db.manager import VectorDBManager
from src.tools import WebSearchTool, CalculatorTool

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

class ChatAgent:
    def __init__(self, model_name=None):
        self.model_name = model_name or settings.PRIMARY_MODEL
        self.vector_db = VectorDBManager()
        self.web_search = WebSearchTool()
        self.calculator = CalculatorTool()
        self.conversation_history = []
        
        self.llm = OllamaLLM(
            model=self.model_name,
            base_url=settings.OLLAMA_BASE_URL,
            temperature=0.7
        )
        
        self.tools = self._create_tools()
        self.agent = self._create_agent()
    
    def _create_tools(self):
        @tool
        def search_web(query: str) -> str:
            """Search the web for current information."""
            results = self.web_search.search(query, max_results=3)
            return self.web_search.format_results(results)
        
        @tool
        def calculate(expression: str) -> str:
            """Perform mathematical calculations."""
            result = self.calculator.calculate(expression)
            return f"Result: {result}" if result is not None else "Could not calculate."
        
        @tool
        def search_knowledge_base(query: str) -> str:
            """Search the local knowledge base."""
            context = self.vector_db.get_relevant_context(query, k=3)
            if context:
                return f"Information from knowledge base:\n\n{context}"
            return "No relevant information found."
        
        return [search_web, calculate, search_knowledge_base]
    
    def _create_agent(self):
        # Convert tools to OpenAI function format
        functions = [convert_to_openai_function(t) for t in self.tools]
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", "You are a helpful AI assistant. You can search the web, do calculations, and search the knowledge base. Use tools when appropriate."),
            MessagesPlaceholder(variable_name="chat_history"),
            ("human", "{input}"),
            MessagesPlaceholder(variable_name="agent_scratchpad"),
        ])
        
        # Bind functions to the LLM
        llm_with_tools = self.llm.bind(functions=functions)
        
        # Create the agent
        agent = (
            {
                "input": lambda x: x["input"],
                "chat_history": lambda x: x["chat_history"],
                "agent_scratchpad": lambda x: format_to_openai_function_messages(x["intermediate_steps"]),
            }
            | prompt
            | llm_with_tools
            | OpenAIFunctionsAgentOutputParser()
        )
        
        return AgentExecutor(agent=agent, tools=self.tools, verbose=True, handle_parsing_errors=True)
    
    def chat(self, message):
        try:
            self.conversation_history.append(HumanMessage(content=message))
            response = self.agent.invoke({
                "input": message,
                "chat_history": self.conversation_history[:-1],
                "intermediate_steps": []
            })
            response_text = response['output']
            self.conversation_history.append(AIMessage(content=response_text))
            if len(self.conversation_history) > 20:
                self.conversation_history = self.conversation_history[-20:]
            return response_text
        except Exception as e:
            logger.error(f"Error: {e}")
            return f"Error: {str(e)}"
    
    def add_to_knowledge_base(self, file_path, file_type="pdf"):
        if file_type == "pdf":
            success = self.vector_db.add_pdf(file_path)
        elif file_type == "text":
            success = self.vector_db.add_text_file(file_path)
        else:
            return f"Unsupported file type: {file_type}"
        return f"Added {file_path}" if success else f"Failed to add {file_path}"
    
    def clear_conversation(self):
        self.conversation_history = []