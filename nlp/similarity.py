from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer('all-MiniLM-L6-v2')

def is_duplicate(tasks,new_task):
    if not tasks:
        return False
    corpus = [t['raw']for t in tasks] + [new_task]
    tfidf = TfidfVectorizer().fit_transform(corpus)
    tfidf_sim = cosine_similarity(tfidf[-1],tfidf[:-1])

    embeddings = model.encode(corpus)
    embed_sim = cosine_similarity([embeddings[-1]],embeddings[:-1])

    return np.max(tfidf_sim)>0.8 or np.max(embed_sim)>0.85
