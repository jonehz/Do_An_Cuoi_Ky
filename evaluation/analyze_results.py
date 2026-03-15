import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict

def analyze_survey_results(results_file: str):
    """Phân tích kết quả khảo sát"""
    df = pd.read_csv(results_file)
    
    # Tính điểm trung bình
    avg_a = df[['context_a', 'understand_a', 'learning_a']].mean()
    avg_b = df[['context_b', 'understand_b', 'learning_b']].mean()
    
    # Vẽ biểu đồ so sánh
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    metrics = ['Context', 'Understanding', 'Learning Support']
    
    for i, metric in enumerate(metrics):
        axes[i].bar(['LLM only', 'LLM+RAG'], [avg_a[i], avg_b[i]])
        axes[i].set_title(metric)
        axes[i].set_ylim(0, 5)
    
    plt.tight_layout()
    plt.savefig('evaluation/comparison_results.png')
    
    # Thống kê preference
    preference = df['preference'].value_counts()
    
    print("=== KẾT QUẢ ĐÁNH GIÁ ===")
    print(f"Số người tham gia: {len(df)}")
    print(f"\nĐiểm trung bình:")
    print(f"LLM only: {avg_a.mean():.2f}/5")
    print(f"LLM+RAG: {avg_b.mean():.2f}/5")
    print(f"\nNgười dùng thích:")
    print(f"Mode A: {preference.get('A', 0)}")
    print(f"Mode B: {preference.get('B', 0)}")
    
    return avg_a, avg_b, preference