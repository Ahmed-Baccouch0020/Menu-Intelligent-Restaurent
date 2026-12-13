import os

import certifi
from dotenv import load_dotenv
from pydantic_settings import BaseSettings, SettingsConfigDict

load_dotenv()

ssl_cert = os.environ.get('SSL_CERT_FILE')
if not ssl_cert or not os.path.exists(ssl_cert):
    os.environ['SSL_CERT_FILE'] = certifi.where()


class Settings(BaseSettings):
    openai_api_key: str = ''
    openai_chat_model: str = 'gpt-4o-mini'
    openai_embed_model: str = 'text-embedding-3-small'
    embedding_dimension: int = 1536

    pinecone_api_key: str = ''
    pinecone_index: str = 'restaurent-agentic-demo'

    api_token: str = ''
    allowed_origins: str = 'http://localhost:5000,http://127.0.0.1:5000'

    model_config = SettingsConfigDict(env_file='.env', extra='ignore')


settings = Settings()