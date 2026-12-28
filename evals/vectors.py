"""Turn the short text of every report into numbers, for the alarm's replay."""
import numpy as np

from radar.clean import short_text
from radar.embeddings import embeddings
from radar.store import db

if __name__ == "__main__":
    rows = db.execute("SELECT number, title, body FROM reports ORDER BY number").fetchall()
    texts = ["query: " + short_text(title, body) for _, title, body in rows]
    vectors = np.zeros((len(rows), 384), dtype="float32")
    by_length = sorted(range(len(rows)), key=lambda i: len(texts[i]))  # texts of equal length together are faster
    for i in range(0, len(rows), 1000):
        batch = by_length[i:i + 1000]
        vectors[batch] = embeddings.embed_documents([texts[j] for j in batch])
        print("Done", i + len(batch), "of", len(rows), flush=True)
    np.savez("data/short_vectors.npz", numbers=np.array([row[0] for row in rows]), vectors=vectors)
