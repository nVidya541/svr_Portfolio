"""Sales Operations Agent API - portable demo with MCP-style tool contracts."""
from __future__ import annotations

import re
import time
from typing import Any

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Sales Operations Agent", version="1.0.0")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


KNOWLEDGE = [
    {"id": "account-northstar", "text": "Northstar renewal is in 45 days. Health is yellow due to a delayed implementation and one unresolved billing issue.", "tags": ["northstar", "renewal", "health"]},
    {"id": "renewal-policy", "text": "Escalate renewals below 60 days when account health is yellow or an implementation issue is unresolved.", "tags": ["renewal", "escalation", "policy"]},
    {"id": "crm-policy", "text": "CRM writes require explicit account and field context. High-impact updates should require human approval.", "tags": ["crm", "tool", "approval"]},
]

TOOLS = {
    "lookup_account": {"description": "Look up account health and renewal details", "endpoint": "/tools/lookup-account"},
    "create_ticket": {"description": "Create a support escalation ticket", "endpoint": "/tools/create-ticket"},
    "update_opportunity": {"description": "Propose an opportunity update for approval", "endpoint": "/tools/update-opportunity"},
}


class ChatRequest(BaseModel):
    message: str
    conversation_id: str = "demo"


class ChatResponse(BaseModel):
    answer: str
    intent: str
    confidence: float
    sources: list[str]
    tool_calls: list[dict[str, Any]]
    trace_id: str


def retrieve(query: str, limit: int = 2) -> list[dict[str, str]]:
    terms = set(re.findall(r"[a-z0-9]+", query.lower()))
    ranked = []
    for document in KNOWLEDGE:
        words = set(re.findall(r"[a-z0-9]+", (document["text"] + " " + " ".join(document["tags"])).lower()))
        score = len(terms & words) / max(len(terms), 1)
        ranked.append((score, document))
    ranked.sort(key=lambda item: item[0], reverse=True)
    return [document for score, document in ranked[:limit] if score > 0]


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.get("/tools")
def tools() -> dict[str, Any]:
    return TOOLS


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    started = time.time()
    query = request.message.lower()
    documents = retrieve(query)
    if any(word in query for word in ("renew", "northstar", "account")):
        intent = "account_renewal"
        confidence = 0.91
        tool_calls = [{"tool": "lookup_account", "status": "proposed"}]
        answer = "Northstar is yellow-health and renews in 45 days. The renewal is at risk because of an unresolved implementation issue."
    elif any(word in query for word in ("ticket", "escalate", "support")):
        intent = "create_escalation"
        confidence = 0.88
        tool_calls = [{"tool": "create_ticket", "status": "requires_approval"}]
        answer = "I identified a support escalation request. This action requires human approval before a CRM case is created."
    else:
        intent = "grounded_search"
        confidence = 0.52
        tool_calls = []
        answer = "No sufficiently grounded account or policy match was found. A human reviewer should validate the request."

    trace_id = f"trace-{int(started * 1000)}"
    return ChatResponse(
        answer=answer,
        intent=intent,
        confidence=confidence,
        sources=[document["id"] for document in documents],
        tool_calls=tool_calls,
        trace_id=trace_id,
    )
