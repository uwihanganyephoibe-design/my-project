import os
import logging
from typing import List, Dict, Any
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.vectorstores import Chroma
from langchain_community.embeddings import HuggingFaceEmbeddings
from src.config.settings import settings

logging.basicConfig(level=settings.LOG_LEVEL)
logger = logging.getLogger(__name__)

class VectorDBManager:
    def __init__(self):
        self.embeddings = HuggingFaceEmbeddings(model_name=settings.EMBEDDING_MODEL)
        self.vector_store = None
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=settings.CHUNK_SIZE,
            chunk_overlap=settings.CHUNK_OVERLAP
        )
        self._init_vector_store()
    
    def _init_vector_store(self):
        if os.path.exists(settings.VECTOR_DB_PATH):
            try:
                self.vector_store = Chroma(
                    persist_directory=settings.VECTOR_DB_PATH,
                    embedding_function=self.embeddings
                )
                logger.info(f"Loaded vector store from {settings.VECTOR_DB_PATH}")
            except Exception as e:
                logger.error(f"Error loading vector store: {e}")
                self.vector_store = None
        else:
            self.vector_store = None
    
    def add_documents(self, documents, collection_name="default"):
        try:
            chunks = self.text_splitter.split_documents(documents)
            if self.vector_store is None:
                self.vector_store = Chroma.from_documents(
                    documents=chunks,
                    embedding=self.embeddings,
                    persist_directory=settings.VECTOR_DB_PATH,
                    collection_name=collection_name
                )
            else:
                self.vector_store.add_documents(chunks)
            self.vector_store.persist()
            logger.info(f"Added {len(chunks)} chunks")
            return True
        except Exception as e:
            logger.error(f"Error: {e}")
            return False
    
    def add_pdf(self, pdf_path, collection_name="default"):
        try:
            loader = PyPDFLoader(pdf_path)
            documents = loader.load()
            return self.add_documents(documents, collection_name)
        except Exception as e:
            logger.error(f"Error loading PDF: {e}")
            return False
    
    def add_text_file(self, file_path, collection_name="default"):
        try:
            loader = TextLoader(file_path, encoding='utf-8')
            documents = loader.load()
            return self.add_documents(documents, collection_name)
        except Exception as e:
            logger.error(f"Error loading text: {e}")
            return False
    
    def similarity_search(self, query, k=4):
        if self.vector_store is None:
            return []
        try:
            return self.vector_store.similarity_search(query, k=k)
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def get_relevant_context(self, query, k=3):
        docs = self.similarity_search(query, k=k)
        return "\n\n".join([doc.page_content for doc in docs])