import re
from PyPDF2 import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer

def extract_text_from_pdf(stream):
    reader = PdfReader(stream)
    texts = []
    for p in reader.pages:
        try:
            texts.append(p.extract_text() or "")
        except Exception:
            texts.append("")
    return "\n".join(texts)

def extract_tags_from_text(text, top_k=8):
    sentences = re.split(r'[\n\.?!]+', text)
    sentences = [s.strip() for s in sentences if s.strip()]
    if not sentences:
        return []
    vec = TfidfVectorizer(stop_words='english', max_features=2000)
    X = vec.fit_transform(sentences)
    scores = X.sum(axis=0).A1
    terms = vec.get_feature_names_out()
    pairs = list(zip(terms, scores))
    pairs.sort(key=lambda x: x[1], reverse=True)
    tags = [t for t,_ in pairs[:top_k]]
    return tags
