#!/usr/bin/env python
"""Script để khởi tạo knowledge base cho RAG"""
import asyncio
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.services.simple_rag_service import RAGService
from langchain.document_loaders import TextLoader, DirectoryLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter

async def init_knowledge_base():
    """Khởi tạo vector store với dữ liệu mẫu"""
    
    print("Initializing knowledge base...")
    
    # Khởi tạo RAG service
    rag_service = RAGService()
    
    # Đường dẫn đến knowledge base
    kb_path = "data/knowledge_base"
    
    # Load all text files
    loader = DirectoryLoader(
        kb_path,
        glob="**/*.txt",
        loader_cls=TextLoader
    )
    
    documents = loader.load()
    print(f"Loaded {len(documents)} documents")
    
    # Split documents
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=50,
        separators=["\n\n", "\n", ".", "!", "?", ",", " ", ""]
    )
    
    chunks = text_splitter.split_documents(documents)
    print(f"Split into {len(chunks)} chunks")
    
    # Add metadata
    for chunk in chunks:
        # Extract situation from filename
        source = chunk.metadata.get("source", "")
        if "restaurant" in source:
            chunk.metadata["situation"] = "restaurant"
        elif "interview" in source:
            chunk.metadata["situation"] = "interview"
        elif "direction" in source:
            chunk.metadata["situation"] = "direction"
    
    # Add to vector store
    await rag_service.add_documents(chunks)
    print("Knowledge base initialized successfully!")

if __name__ == "__main__":
    asyncio.run(init_knowledge_base())