import bm25s
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings

from radar.clean import clean
from radar.store import db

embeddings = HuggingFaceEmbeddings(
    model_name="intfloat/multilingual-e5-small",
    encode_kwargs={"normalize_embeddings": True},
)
vector_store = Chroma(
    collection_name="vscode_reports",
    embedding_function=embeddings,
    persist_directory="data/chroma",
)


def make_document(number, title, body):
    """Turn a report into a LangChain Document."""
    text = "query: " + title + "\n" + clean(body)  # this model needs "query: "
    return Document(page_content=text, metadata={"number": number, "title": title})


def build_index(start, end):
    """Put the reports created from start up to (not including) end into Chroma."""
    rows = db.execute(
        "SELECT number, title, body FROM reports WHERE created_at >= ? AND created_at < ?",
        (start, end),
    ).fetchall()
    done = set(vector_store.get(include=[])["ids"])
    rows = [row for row in rows if str(row[0]) not in done]

    for i in range(0, len(rows), 500):
        documents = [make_document(*row) for row in rows[i:i + 500]]
        ids = [str(document.metadata["number"]) for document in documents]
        vector_store.add_documents(documents, ids=ids)
        print("Indexed", i + len(documents), "of", len(rows))


def search(number, title, body, k=5):
    """Return the k most similar older reports."""
    query = make_document(number, title, body).page_content
    return vector_store.similarity_search(
        query,
        k=k,
        filter={"number": {"$lt": number}},  # only older reports, never the future
    )


# Keyword search: built in memory from the database each time this file is loaded
rows = db.execute("SELECT number, title, body FROM reports ORDER BY number").fetchall()
numbers = [row[0] for row in rows]
index = bm25s.BM25()
index.index(
    bm25s.tokenize([title + "\n" + clean(body) for number, title, body in rows], show_progress=False),
    show_progress=False,
)


def keyword_search(number, title, body, k=5):
    """Return the numbers of the k best older reports by shared words."""
    words = bm25s.tokenize(title + "\n" + clean(body), return_ids=False, show_progress=False)[0]
    if not words:
        return []
    older = numbers.index(number)              # how many reports came before this one
    scores = index.get_scores(words)[:older]  # only older reports, never the future
    best = scores.argsort()[::-1][:k]         # positions of the k highest scores
    return [numbers[i] for i in best]


def hybrid_search(number, title, body, k=7):
    """Combine both searches: reports ranked high by both come first."""
    meaning = [match.metadata["number"] for match in search(number, title, body, k=20)]
    keyword = keyword_search(number, title, body, k=20)

    points = {}
    for results in [meaning, keyword]:
        for rank, report in enumerate(results, start=1):
            points[report] = points.get(report, 0) + 1 / (60 + rank)
    best = sorted(points, key=points.get, reverse=True)  # most points first
    return best[:k]


if __name__ == "__main__":
    build_index("2026-01-01", "2026-12-28")

    report = db.execute("SELECT number, title, body FROM reports WHERE number = 306738").fetchone()
    print("New report:", report[0], report[1])
    for match in search(*report):
        print("  ", match.metadata["number"], match.metadata["title"])
