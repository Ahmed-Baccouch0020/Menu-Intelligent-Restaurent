from functools import lru_cache
from openai import OpenAI
from pinecone import Pinecone, ServerlessSpec

from app.config import settings as settings


@lru_cache
def clients():
    if not settings.openai_api_key or not settings.pinecone_api_key:
        raise ValueError("OPENAI and PINECONE API KEYS must be set")
    return (
        OpenAI(api_key=settings.openai_api_key),
        Pinecone(api_key=settings.pinecone_api_key),
    )


def ensure_index():
    _, pc = clients()
    if not pc.has_index(settings.pinecone_index):
        pc.create_index(
            name=settings.pinecone_index,
            dimension=settings.embedding_dimension,
            metric='cosine',
            spec=ServerlessSpec(cloud='aws', region='us-east-1')
        )
    return pc.Index(settings.pinecone_index)


def embed(texts):
    openai_client, _ = clients()
    result = openai_client.embeddings.create(
        model=settings.openai_embed_model,
        input=texts,
        dimensions=settings.embedding_dimension,
    )
    return [e.embedding for e in result.data]


def search_kb(query, top_k=8):
    index = ensure_index()
    vector = embed([query])[0]
    result = index.query(vector=vector, top_k=top_k, include_metadata=True)
    return [
        {
            'page': m.metadata.get('page'),
            'text': m.metadata.get('text', ''),
            'score': round(m.score, 3),
            'source': 'MENU RESTAURANT',
        }
        for m in result.matches
        if m.score >= 0.2
    ]