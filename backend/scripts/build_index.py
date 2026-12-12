"""Reconstruit la base ChromaDB (même logique que notebooks/02_embeddings.ipynb).

À lancer une seule fois si data/chroma_db n'existe pas (≈10 min sur CPU).
Depuis backend/ :
    python -m scripts.build_index
"""

import pandas as pd
import chromadb
from sentence_transformers import SentenceTransformer

from app.config import BACKEND_DIR, settings

csv_path = BACKEND_DIR.parent / "data" / "tickets_clean_avec_text_column.csv"
df = pd.read_csv(csv_path)
print("Nombre de tickets :", len(df))

model = SentenceTransformer(settings.embedding_model)
embeddings = model.encode(df["text_for_embedding"].tolist(), show_progress_bar=True)

client = chromadb.PersistentClient(path=settings.chroma_path)
collection = client.get_or_create_collection(
    name=settings.chroma_collection,
    metadata={"hnsw:space": "cosine"},
)

ids = df["ticket_id"].astype(str).tolist()
documents = df["text_for_embedding"].tolist()
metadatas = [
    {
        "title": str(row["title"]),
        "category": str(row["category"]),
        "type": str(row["type"]),
        "priority": str(row["priority"]),
        "solution": str(row["solution"]),
        "tags": str(row["tags"]),
    }
    for _, row in df.iterrows()
]

batch_size = 5000
for start in range(0, len(ids), batch_size):
    end = min(start + batch_size, len(ids))
    collection.upsert(
        ids=ids[start:end],
        embeddings=embeddings[start:end].tolist(),
        documents=documents[start:end],
        metadatas=metadatas[start:end],
    )
    print(f"Tickets ajoutés : {start} → {end}")

print("Nombre de tickets dans ChromaDB :", collection.count())
