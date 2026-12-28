"""The API: send a report, get back its matches. Start: uvicorn app.api:app"""
from threading import Lock

from fastapi import FastAPI
from langchain_core.exceptions import OutputParserException
from pydantic import BaseModel, Field

from radar import finder
from radar.judge import judge
from radar.live import load_alerts
from radar.store import db

lock = Lock()  # one search at a time: they share one database connection


class NewReport(BaseModel):
    title: str = Field(min_length=3, max_length=300)
    body: str = Field(default="", max_length=60_000)
    ask_gemini: bool = False


app = FastAPI(title="RegressionRadar", description="Student project, not connected to Microsoft.")


@app.get("/health")
def health():
    return {"ok": True, "reports": len(finder.numbers)}


@app.get("/alerts")
def alerts():
    return load_alerts()


@app.post("/match")
def match(report: NewReport):
    """The most similar older reports, and Gemini's verdict if you ask for it."""
    newest = finder.numbers[-1] + 1  # a new report may be compared with everything saved
    with lock:
        numbers = finder.hybrid_search(newest, report.title, report.body)
        rows = [db.execute("SELECT number, title, url FROM reports WHERE number = ?", (n,)).fetchone() for n in numbers]
        verdict = None
        if report.ask_gemini:
            try:
                verdict = judge(newest, report.title, report.body).model_dump()
            except OutputParserException:
                verdict = {"answer": "not_enough_info", "match": None}
    return {"matches": [dict(zip(("number", "title", "url"), row)) for row in rows], "verdict": verdict}
