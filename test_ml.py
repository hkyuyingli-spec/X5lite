import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def test_ml_pipeline():
    print("Testing Machine Learning Stack (numpy & scikit-learn)...")
    
    # 1. Prepare sample texts
    documents = [
        "The Lo Shu Magic Square is a 3x3 mathematical grid.",
        "The Lo Shu square is a 3 by 3 grid where numbers sum to 15.",
        "Machine learning is a subfield of artificial intelligence."
    ]
    
    print("\nSample Documents:")
    for i, doc in enumerate(documents, 1):
        print(f"  {i}: '{doc}'")
        
    # 2. Extract TF-IDF features (fit & transform)
    print("\nVectorizing documents using TfidfVectorizer...")
    vectorizer = TfidfVectorizer()
    tfidf_matrix = vectorizer.fit_transform(documents)
    print(f"TF-IDF Matrix Shape: {tfidf_matrix.shape} (3 documents, {tfidf_matrix.shape[1]} unique terms)")
    
    # 3. Calculate cosine similarity
    print("\nCalculating cosine similarity matrix...")
    similarity_matrix = cosine_similarity(tfidf_matrix)
    
    print("\nSimilarity Scores Matrix:")
    print(np.round(similarity_matrix, 4))
    
    # Analyze semantic distance
    sim_1_2 = similarity_matrix[0][1]
    sim_1_3 = similarity_matrix[0][2]
    print(f"\nSimilarity between Doc 1 & Doc 2 (Related: Lo Shu squares): {sim_1_2:.4f}")
    print(f"Similarity between Doc 1 & Doc 3 (Unrelated: ML definitions): {sim_1_3:.4f}")
    
    if sim_1_2 > sim_1_3:
        print("\n[+] Verification SUCCESS: Machine learning stack (TF-IDF & Cosine Similarity) is fully functional and ready!")
    else:
        print("\n[-] Verification FAILED: Unexpected similarity metrics.")

if __name__ == "__main__":
    test_ml_pipeline()
