import os
import json
from dotenv import load_dotenv
import numpy as np
from models import Material  # make sure models.py has Material

# Load environment variables from .env
env_path = os.path.join(os.path.dirname(__file__), '.env')
load_dotenv(dotenv_path=env_path)

api_key = os.environ.get("OPENAI_API_KEY")

# Try to import OpenAI only if key is available
if api_key:
    from openai import OpenAI
    client = OpenAI(api_key=api_key)
    print("✅ Using OpenAI API for embeddings.")
else:
    print("⚠️ OPENAI_API_KEY not found! Running in OFFLINE MODE (random embeddings).")

    import random

    class DummyClient:
        class embeddings:
            @staticmethod
            def create(model, input):
                # Generate random embedding of length 1536
                return type("obj", (), {
                    "data": [type("emb", (), {"embedding": [random.random() for _ in range(1536)]})()]
                })

    client = DummyClient()

# Cache file for embeddings
CACHE_FILE = "material_embeddings_cache.json"


def build_material_embeddings(db_session, use_cache=True):
    """
    Build or load embeddings for all materials in the database.
    Returns a dictionary {material_id: embedding}.
    """
    # Load existing cache
    cache = {}
    if use_cache and os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r", encoding="utf-8") as f:
            cache = json.load(f)

    embeddings_dict = {}
    materials = db_session.query(Material).all()

    for m in materials:
        mid_str = str(m.id)
        if use_cache and mid_str in cache:
            embeddings_dict[m.id] = cache[mid_str]
        else:
            content = m.title + " " + (m.tags or "")
            emb = client.embeddings.create(
                model=os.environ.get("EMBED_MODEL", "text-embedding-3-small"),
                input=content
            ).data[0].embedding
            embeddings_dict[m.id] = emb
            cache[mid_str] = emb

    # Save cache
    with open(CACHE_FILE, "w", encoding="utf-8") as f:
        json.dump(cache, f)

    return embeddings_dict


def recommend_by_query(db_session, query, top_k=5, subject=None, use_cache=True):
    """
    Recommend top_k materials based on a query.
    Returns a list of Material objects.
    """
    from operator import itemgetter

    # Load material embeddings
    embeddings_dict = build_material_embeddings(db_session, use_cache=use_cache)

    # Filter materials by subject if provided
    materials = db_session.query(Material)
    if subject:
        materials = materials.filter_by(subject=subject)
    materials = materials.all()

    # Compute query embedding
    query_emb = client.embeddings.create(
        model=os.environ.get("EMBED_MODEL", "text-embedding-3-small"),
        input=query
    ).data[0].embedding

    # Cosine similarity
    def cosine_sim(a, b):
        a = np.array(a)
        b = np.array(b)
        return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

    scored = []
    for m in materials:
        emb = embeddings_dict.get(m.id)
        if emb:
            sim = cosine_sim(query_emb, emb)
            scored.append((sim, m))

    # Sort by similarity descending
    scored.sort(key=itemgetter(0), reverse=True)
    top_materials = [m for sim, m in scored[:top_k]]
    return top_materials
