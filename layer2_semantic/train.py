# layer2_semantic/train.py
"""
Run ONCE (or after schema changes) to populate ChromaDB.
python -m layer2_semantic.train
"""
import os
from vanna.chromadb import ChromaDB_VectorStore
from vanna.google import GoogleGeminiChat
from layer2_semantic.ddl_statements import DDL_STATEMENTS
from layer2_semantic.documentation import DOCUMENTATION
from layer2_semantic.golden_sql import GOLDEN_SQL
from dotenv import load_dotenv

load_dotenv()

class NLSQLVanna(ChromaDB_VectorStore, GoogleGeminiChat):
    """Compose ChromaDB vector store with Gemini chat backend."""
    def __init__(self, config=None):
        ChromaDB_VectorStore.__init__(self, config=config)
        GoogleGeminiChat.__init__(self, config=config)

def get_trained_vanna() -> NLSQLVanna:
    vn = NLSQLVanna(config={
        "api_key": os.getenv("GEMINI_API_KEY"),
        "model": "gemini-1.5-pro",
        "path": "./chroma_store",          # Persists to disk
    })
    return vn

def train_all():
    vn = get_trained_vanna()

    print("[train] Training on DDL statements...")
    for ddl in DDL_STATEMENTS:
        vn.train(ddl=ddl)

    print("[train] Training on documentation...")
    for doc in DOCUMENTATION:
        vn.train(documentation=doc)

    print("[train] Training on golden SQL pairs...")
    for pair in GOLDEN_SQL:
        vn.train(question=pair["question"], sql=pair["sql"])

    print(f"[train] Complete. Training data count: {vn.get_training_data()}")
    return vn

if __name__ == "__main__":
    train_all()