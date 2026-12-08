"""Peach Dot API — local development foundation."""

from fastapi import FastAPI, Query

from .agent import handle_chat
from .schemas import (
    ChatRequest,
    ChatResponse,
    ConversationCreateRequest,
    ConversationDeleteRequest,
    ConversationRenameRequest,
    HealthResponse,
    MemoryCreateRequest,
)
from . import storage

app = FastAPI(
    title="Peach Dot API",
    description="Backend foundation for the Peach Corp personal AI agent.",
    version="0.3.0",
)


@app.get("/health", response_model=HealthResponse, tags=["system"])
def health() -> HealthResponse:
    return HealthResponse(version="0.3.0")


@app.get("/api/v1/conversations", tags=["conversations"])
def conversations(workspace: str = Query(pattern="^(personal|peach_corp)$")):
    return {"conversations": storage.list_conversations(workspace)}


@app.post("/api/v1/conversations", status_code=201, tags=["conversations"])
def create_conversation(request: ConversationCreateRequest):
    return {"conversation": storage.create_conversation(request.workspace, request.title)}


@app.get("/api/v1/conversations/{conversation_id}", tags=["conversations"])
def get_conversation(
    conversation_id: str,
    workspace: str = Query(pattern="^(personal|peach_corp)$"),
):
    return {"conversation": storage.get_conversation(conversation_id, workspace)}


@app.patch("/api/v1/conversations/{conversation_id}", tags=["conversations"])
def rename_conversation(conversation_id: str, request: ConversationRenameRequest):
    return {
        "conversation": storage.rename_conversation(
            conversation_id, request.workspace, request.title
        )
    }


@app.delete("/api/v1/conversations/{conversation_id}", tags=["conversations"])
def delete_conversation(conversation_id: str, request: ConversationDeleteRequest):
    storage.delete_conversation(conversation_id, request.workspace)
    return {"status": "deleted", "id": conversation_id}


@app.get("/api/v1/conversations/{conversation_id}/messages", tags=["conversations"])
def messages(
    conversation_id: str,
    workspace: str = Query(pattern="^(personal|peach_corp)$"),
):
    return {"messages": storage.list_messages(conversation_id, workspace)}


@app.get("/api/v1/memories", tags=["memories"])
def memories(workspace: str = Query(pattern="^(personal|peach_corp)$")):
    return {"memories": storage.list_memories(workspace)}


@app.post("/api/v1/memories", status_code=201, tags=["memories"])
def create_memory(request: MemoryCreateRequest):
    return {
        "memory": storage.create_memory(
            request.workspace, request.content, request.category
        )
    }


@app.delete("/api/v1/memories/{memory_id}", tags=["memories"])
def delete_memory(
    memory_id: str,
    workspace: str = Query(pattern="^(personal|peach_corp)$"),
):
    storage.delete_memory(memory_id, workspace)
    return {"status": "deleted", "id": memory_id}


@app.post("/api/v1/chat", response_model=ChatResponse, tags=["agent"])
def chat(request: ChatRequest) -> ChatResponse:
    """Store each exchange in its isolated Cloudflare workspace."""
    if request.conversation_id:
        conversation = storage.get_conversation(
            request.conversation_id, request.workspace
        )
        conversation_id = conversation["id"]
    else:
        title = " ".join(request.message.split())[:60] or "Nouvelle conversation"
        conversation = storage.create_conversation(request.workspace, title)
        conversation_id = conversation["id"]

    storage.add_message(
        conversation_id, request.workspace, "user", request.message
    )
    response = handle_chat(request)
    storage.add_message(
        conversation_id, request.workspace, "assistant", response.reply
    )
    response.conversation_id = conversation_id
    return response
