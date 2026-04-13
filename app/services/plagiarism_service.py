import re
import os
import numpy as np
import joblib
from difflib import SequenceMatcher
from itertools import combinations

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
from app.services.model_loader import load_model


base_dir = os.path.dirname(os.path.dirname(os.path.dirname(__file__)))
model_path = os.path.join(base_dir, "saved_model", "full_pipeline.pkl")
pipeline = load_model()

ml_model = pipeline["model"]
sbert_model_name = pipeline["sbert_model"]

sbert = SentenceTransformer(sbert_model_name)


# ---------------------------
# HELPERS
# ---------------------------

def normalize(text):
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

def tokenize(text):
    return text.split()

def get_ngrams(tokens, n):
    return [" ".join(tokens[i:i+n]) for i in range(len(tokens)-n+1)]

def jaccard(a, b):
    return len(a & b) / len(a | b) if len(a | b) else 0

def seq_sim(a, b):
    return SequenceMatcher(None, a, b).ratio()

def longest_common_phrase(t1, t2):
    matcher = SequenceMatcher(None, t1, t2)
    match = max(matcher.get_matching_blocks(), key=lambda x: x.size)
    return match.size


# ---------------------------
# MAIN FUNCTION
# ---------------------------

def check_plagiarism(student_answers):

    ids = []
    texts = []
    tokens_list = []

    for row in student_answers:
        ids.append(row["student_id"])
        norm = normalize(row["answer"])
        texts.append(norm)
        tokens_list.append(tokenize(norm))

    tfidf = TfidfVectorizer(ngram_range=(1,2))
    tfidf_matrix = tfidf.fit_transform(texts)
    tfidf_sim = cosine_similarity(tfidf_matrix)

    embeddings = sbert.encode(texts, normalize_embeddings=True)
    sbert_sim = cosine_similarity(embeddings)

    results = []

    for i, j in combinations(range(len(texts)), 2):

        t1, t2 = tokens_list[i], tokens_list[j]

        lev = seq_sim(texts[i], texts[j])
        j3 = jaccard(set(get_ngrams(t1,3)), set(get_ngrams(t2,3)))
        j4 = jaccard(set(get_ngrams(t1,4)), set(get_ngrams(t2,4)))
        lcp = longest_common_phrase(t1, t2)

        tfidf_score = tfidf_sim[i][j]
        sbert_score = sbert_sim[i][j]

        features = np.array([[lev, j3, j4, lcp, tfidf_score, sbert_score]])

        prob = ml_model.predict_proba(features)[0][1] * 100

        if prob >= 85:
            label = "high_confidence_suspicious_pair"
        elif prob >= 65:
            label = "suspicious_pair"
        elif prob >= 50:
            label = "weak_suspicious_pair"
        else:
            label = "acceptable"

        results.append({
            "student_1": ids[i],
            "student_2": ids[j],
            "score": round(prob, 2),
            "label": label
        })

    return results