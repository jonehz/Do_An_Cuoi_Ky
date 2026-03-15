import chromadb
import openai
from chromadb.config import Settings
from app.core.config import settings
import os
from typing import List, Optional
from openai import OpenAI

class SimpleRAGService:
    def __init__(self):
        """Khởi tạo RAG service với ChromaDB"""
        try:
            # Khởi tạo ChromaDB client
            self.chroma_client = chromadb.PersistentClient(
                path=settings.CHROMA_DB_PATH,
                settings=Settings(
                    anonymized_telemetry=False
                )
            )
            
            # Set OpenAI API key
            openai.api_key = settings.OPENAI_API_KEY
            
            # Tạo hoặc lấy collection
            self.collection = self.chroma_client.get_or_create_collection(
                name="english_conversations"
            )
            
            print(f"✅ RAGService initialized with ChromaDB at {settings.CHROMA_DB_PATH}")
            
        except Exception as e:
            print(f"❌ Error initializing RAGService: {str(e)}")
            raise
    
    def _get_embedding(self, text: str) -> List[float]:
        """Tạo embedding sử dụng OpenAI API"""
        try:
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            client = OpenAI(api_key=settings.OPENAI_API_KEY)
            response = client.embeddings.create(
            model=settings.EMBEDDING_MODEL,
            input=text
        )
            return response.data[0].embedding
        except Exception as e:
            print(f"❌ Error creating embedding: {str(e)}")
            return [0.0] * 1536
    
    def add_documents(self, texts: List[str], metadatas: List[dict] = None, ids: List[str] = None):
        """Thêm documents vào ChromaDB"""
        try:
            if ids is None:
                ids = [f"doc_{i}" for i in range(len(texts))]
            
            if metadatas is None:
                metadatas = [{}] * len(texts)
            
            # Tạo embeddings
            print(f"📊 Creating embeddings for {len(texts)} documents...")
            embeddings = [self._get_embedding(text) for text in texts]
            
            # Thêm vào collection
            self.collection.add(
                documents=texts,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
            print(f"✅ Added {len(texts)} documents to collection")
            
        except Exception as e:
            print(f"❌ Error adding documents: {str(e)}")
            raise
    
    def retrieve_context(self, query: str, situation: str = None, n_results: int = 3) -> str:
        """Truy xuất context liên quan"""
        try:
            # Tạo embedding cho query
            query_embedding = self._get_embedding(query)
            
            # Tạo filter nếu có situation
            where = {"situation": situation} if situation else None
            
            # Query
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=n_results,
                where=where
            )
            
            if not results['documents'] or not results['documents'][0]:
                return ""
            
            # Format kết quả
            contexts = []
            for i, (doc, metadata, distance) in enumerate(zip(
                results['documents'][0],
                results['metadatas'][0],
                results['distances'][0]
            )):
                # Convert distance to similarity score (1 - distance)
                similarity = 1 - distance
                source = metadata.get('source', 'unknown')
                contexts.append(f"[Example {i+1} from {source} (similarity: {similarity:.2f})]:\n{doc}")
            
            return "\n\n---\n\n".join(contexts)
            
        except Exception as e:
            print(f"❌ Error retrieving context: {str(e)}")
            return ""
    
    def inspect_collection(self):
        """Xem dữ liệu trong collection"""
        try:
            # Đếm số lượng
            count = self.collection.count()
            print(f"\n📊 Collection có {count} documents")
            
            # Lấy vài document đầu tiên
            if count > 0:
                results = self.collection.get(limit=5)
                for i, (doc, meta) in enumerate(zip(results['documents'], results['metadatas'])):
                    print(f"\n--- Document {i+1} ---")
                    print(f"Metadata: {meta}")
                    print(f"Content: {doc[:150]}...")  # In 150 ký tự đầu
            else:
                print("⚠️ Collection chưa có dữ liệu. Hãy chạy scripts/init_kb.py trước.")
            
            return count
        except Exception as e:
            print(f"❌ Error inspecting collection: {str(e)}")
            return 0
    
    def delete_collection(self):
        """Xóa collection hiện tại"""
        try:
            self.chroma_client.delete_collection("english_conversations")
            print("✅ Collection deleted")
        except Exception as e:
            print(f"❌ Error deleting collection: {str(e)}")