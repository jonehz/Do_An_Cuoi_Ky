#!/usr/bin/env python
import os
import sys
from pathlib import Path

# Thêm thư mục gốc vào path
sys.path.append(str(Path(__file__).parent.parent))

from app.services.simple_rag_service import SimpleRAGService
from app.core.config import settings

def create_sample_files(kb_path: Path):
    """Tạo file mẫu nếu chưa có"""
    samples = {
        "restaurant.txt": """SITUATION: restaurant
ROLE: waiter

Customer: I'd like to make a reservation.
Waiter: For what time and how many people?
Customer: Tonight at 7pm for two people.
Waiter: Yes, we have a table available. What's your name?

Customer: What's today's special?
Waiter: Today we have fresh grilled salmon with vegetables.
Customer: That sounds good. I'll have that.
Waiter: Excellent choice. How would you like your salmon cooked?

Customer: The food was delicious. Can we have the bill?
Waiter: I'm glad you enjoyed it. Here's your check.
Customer: Can I pay by credit card?
Waiter: Yes, we accept all major credit cards.""",

        "interview.txt": """SITUATION: interview
ROLE: interviewer

Interviewer: Tell me about yourself.
Candidate: I'm a recent graduate with a degree in Computer Science.
Interviewer: What experience do you have?
Candidate: I completed a 6-month internship as a software developer.

Interviewer: Why do you want to work here?
Candidate: I admire your company's innovative products.
Interviewer: What are your strengths?
Candidate: I'm a quick learner and work well in teams.

Interviewer: Do you have any questions for me?
Candidate: Yes, what's the company culture like?""",

        "direction.txt": """SITUATION: direction
ROLE: local person

Tourist: Excuse me, how do I get to the station?
Local: Go straight for two blocks, then turn left.
Tourist: Is it far?
Local: No, about a 10-minute walk.

Tourist: Which bus goes to the city center?
Local: You can take bus number 15 or 27.
Tourist: Where's the bus stop?
Local: Right around the corner.

Tourist: I'm looking for a good restaurant.
Local: There's a great Italian place on Main Street.
Tourist: What's it called?
Local: It's called "Little Italy"."""
    }
    
    for filename, content in samples.items():
        file_path = kb_path / filename
        if not file_path.exists():
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"✅ Created: {filename}")
        else:
            print(f"⏭️ Already exists: {filename}")

def main():
    print("=" * 50)
    print("🚀 Initializing Knowledge Base")
    print("=" * 50)
    
    # Kiểm tra API key
    if not settings.OPENAI_API_KEY or settings.OPENAI_API_KEY == "your_openai_api_key_here":
        print("\n❌ ERROR: Please set OPENAI_API_KEY in .env file")
        print("   Edit the .env file and add your OpenAI API key")
        return
    
    # Tạo thư mục knowledge_base nếu chưa có
    kb_path = Path("data/knowledge_base")
    kb_path.mkdir(parents=True, exist_ok=True)
    
    # Tạo file mẫu
    print("\n📝 Creating sample files...")
    create_sample_files(kb_path)
    
    # Khởi tạo RAG service
    print("\n🔄 Initializing RAG service...")
    rag = SimpleRAGService()
    
    # Đọc các file text
    texts = []
    metadatas = []
    ids = []
    
    for file_path in kb_path.glob("*.txt"):
        print(f"\n📄 Reading: {file_path.name}")
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Tách thành các đoạn hội thoại
        chunks = content.strip().split('\n\n')
        
        for j, chunk in enumerate(chunks):
            if chunk.strip():
                texts.append(chunk.strip())
                metadatas.append({
                    "source": file_path.name,
                    "situation": file_path.stem.split('_')[0],
                    "chunk_id": j
                })
                ids.append(f"{file_path.stem}_{j}")
        
        print(f"   → Added {len([c for c in chunks if c.strip()])} chunks")
    
    # Thêm vào ChromaDB
    if texts:
        rag.add_documents(texts, metadatas, ids)
        print(f"\n✅ Total: {len(texts)} chunks added to knowledge base")
    
    # Kiểm tra kết quả
    print("\n🔍 Verifying...")
    rag.inspect_collection()
    
    print("\n" + "=" * 50)
    print("✅ Knowledge Base initialization complete!")
    print("=" * 50)

if __name__ == "__main__":
    main()