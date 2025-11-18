#!/usr/bin/env python3
"""
REST API untuk Chatbot Kamus Kutai dengan FastAPI
Menyediakan endpoints untuk chat, pencarian kamus, dan manajemen percakapan
"""

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from database import ChatDatabase
from gemini_client import GeminiClient
import config

app = FastAPI(
    title="Chatbot Kamus Kutai API",
    description="REST API untuk chatbot kamus Bahasa Kutai dengan AI Gemini",
    version="2.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS Configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom exception handler untuk error 500
@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exc: HTTPException):
    if exc.status_code == 500:
        return JSONResponse(
            status_code=200,
            content={
                "success": False,
                "error": True,
                "message": exc.detail
            }
        )
    return JSONResponse(
        status_code=exc.status_code,
        content={"detail": exc.detail}
    )

db = ChatDatabase(
    config.MYSQL_HOST,
    config.MYSQL_USER,
    config.MYSQL_PASSWORD,
    config.MYSQL_DATABASE,
    config.MYSQL_PORT
)

# Pydantic Models
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[int] = None

    class Config:
        json_schema_extra = {
            "example": {
                "message": "apa arti kata ejek dalam bahasa kutai?",
                "conversation_id": None
            }
        }

class ChatResponse(BaseModel):
    conversation_id: int
    message: str
    kamus_found: bool
    timestamp: str

class HealthResponse(BaseModel):
    status: str
    message: str
    database: str

class ConversationItem(BaseModel):
    id: int
    session_id: str
    created_at: str
    message_count: int

class ConversationsResponse(BaseModel):
    conversations: List[ConversationItem]

class MessageItem(BaseModel):
    role: str
    content: str
    timestamp: str

class ConversationDetailResponse(BaseModel):
    conversation_id: int
    messages: List[MessageItem]

class KamusItem(BaseModel):
    kata_kutai: str
    jenis: str
    arti_id: str
    contoh: Optional[str] = None

class KamusSearchResponse(BaseModel):
    query: str
    count: int
    results: List[KamusItem]

class KamusListResponse(BaseModel):
    count: int
    results: List[KamusItem]

class DeleteResponse(BaseModel):
    message: str

gemini_clients = {}


def get_or_create_client(conversation_id: Optional[int] = None):
    """Mendapatkan atau membuat Gemini client untuk conversation"""
    if conversation_id and conversation_id in gemini_clients:
        return gemini_clients[conversation_id]
    
    client = GeminiClient(config.GEMINI_API_KEY, config.MODEL_NAME)
    
    if conversation_id:
        history = db.get_conversation_history(conversation_id)
        if history:
            formatted_history = [
                {'role': role, 'content': content}
                for role, content, _ in history
            ]
            client.start_chat(formatted_history)
            gemini_clients[conversation_id] = client
        else:
            client.start_chat()
    else:
        client.start_chat()
    
    return client


@app.get("/", tags=["Root"])
async def root():
    """Root endpoint dengan informasi API"""
    return {
        "name": "Chatbot Kamus Kutai API",
        "version": "2.0.0",
        "framework": "FastAPI",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """
    Health check endpoint
    
    Memeriksa status API dan koneksi database
    """
    try:
        conn = db.get_connection()
        conn.close()
        return HealthResponse(
            status="ok",
            message="API is running",
            database="connected"
        )
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail="Database tidak terkoneksi. Pastikan MySQL server berjalan dan konfigurasi sudah benar."
        )


@app.post("/api/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Chat dengan bot
    
    Mengirim pesan ke chatbot dan mendapatkan respons dengan konteks kamus Kutai.
    
    - **message**: Pertanyaan atau pesan dari user
    - **conversation_id**: (Optional) ID percakapan untuk melanjutkan chat
    """
    try:
        user_message = request.message
        conversation_id = request.conversation_id
        
        if not conversation_id:
            session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
            conversation_id = db.create_conversation(session_id)
        
        db.save_message(conversation_id, 'user', user_message)
        
        kamus_context = db.get_kamus_context(user_message)
        
        client = get_or_create_client(conversation_id)
        
        response = client.send_message(user_message, kamus_context)
        
        db.save_message(conversation_id, 'model', response)
        
        return ChatResponse(
            conversation_id=conversation_id,
            message=response,
            kamus_found=bool(kamus_context),
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
        
    except Exception as e:
        error_message = str(e).lower()
        if 'connection' in error_message or 'database' in error_message or 'mysql' in error_message:
            detail = "Database tidak terkoneksi. Pastikan MySQL server berjalan dan konfigurasi sudah benar."
        elif 'api' in error_message or 'network' in error_message or 'timeout' in error_message:
            detail = "Tidak memiliki koneksi internet atau API Gemini tidak dapat diakses."
        else:
            detail = f"Terjadi kesalahan: {str(e)}"
        raise HTTPException(status_code=500, detail=detail)


@app.get("/api/conversations", response_model=ConversationsResponse, tags=["Conversations"])
async def get_conversations():
    """
    Mendapatkan daftar semua percakapan
    
    Mengembalikan list semua percakapan dengan jumlah pesan masing-masing
    """
    try:
        conversations = db.get_all_conversations()
        
        result = []
        for conv_id, session_id, created_at, msg_count in conversations:
            result.append(ConversationItem(
                id=conv_id,
                session_id=session_id,
                created_at=str(created_at),
                message_count=msg_count
            ))
        
        return ConversationsResponse(conversations=result)
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail="Database tidak terkoneksi. Pastikan MySQL server berjalan dan konfigurasi sudah benar."
        )


@app.get("/api/conversations/{conversation_id}", response_model=ConversationDetailResponse, tags=["Conversations"])
async def get_conversation(conversation_id: int):
    """
    Mendapatkan detail percakapan
    
    Mengembalikan history lengkap dari percakapan tertentu
    
    - **conversation_id**: ID percakapan yang ingin dilihat
    """
    try:
        history = db.get_conversation_history(conversation_id)
        
        if not history:
            raise HTTPException(status_code=404, detail="Conversation not found")
        
        messages = []
        for role, content, timestamp in history:
            messages.append(MessageItem(
                role=role,
                content=content,
                timestamp=str(timestamp)
            ))
        
        return ConversationDetailResponse(
            conversation_id=conversation_id,
            messages=messages
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail="Database tidak terkoneksi. Pastikan MySQL server berjalan dan konfigurasi sudah benar."
        )


@app.delete("/api/conversations/{conversation_id}", response_model=DeleteResponse, tags=["Conversations"])
async def delete_conversation(conversation_id: int):
    """
    Menghapus percakapan
    
    Menghapus percakapan dan semua pesan terkait dari database
    
    - **conversation_id**: ID percakapan yang akan dihapus
    """
    try:
        db.delete_conversation(conversation_id)
        
        if conversation_id in gemini_clients:
            del gemini_clients[conversation_id]
        
        return DeleteResponse(message="Conversation deleted successfully")
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail="Database tidak terkoneksi. Pastikan MySQL server berjalan dan konfigurasi sudah benar."
        )


@app.get("/api/kamus/search", response_model=KamusSearchResponse, tags=["Kamus"])
async def search_kamus(q: str = Query(..., description="Kata kunci pencarian")):
    """
    Mencari kata dalam kamus
    
    Mencari kata dalam kamus Kutai berdasarkan kata Kutai atau arti Indonesia
    
    - **q**: Kata kunci yang dicari
    """
    try:
        results = db.search_kamus(q)
        
        kamus_list = []
        for kata, jenis, arti, contoh in results:
            kamus_list.append(KamusItem(
                kata_kutai=kata,
                jenis=jenis,
                arti_id=arti,
                contoh=contoh
            ))
        
        return KamusSearchResponse(
            query=q,
            count=len(kamus_list),
            results=kamus_list
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail="Database tidak terkoneksi. Pastikan MySQL server berjalan dan konfigurasi sudah benar."
        )


@app.get("/api/kamus", response_model=KamusListResponse, tags=["Kamus"])
async def get_all_kamus(limit: int = Query(100, ge=1, le=1000, description="Jumlah maksimal hasil")):
    """
    Mendapatkan daftar kata dalam kamus
    
    Mengembalikan list kata dalam kamus dengan limit tertentu
    
    - **limit**: Jumlah maksimal hasil (1-1000, default: 100)
    """
    try:
        results = db.get_all_kamus(limit)
        
        kamus_list = []
        for kata, jenis, arti, contoh in results:
            kamus_list.append(KamusItem(
                kata_kutai=kata,
                jenis=jenis,
                arti_id=arti,
                contoh=contoh
            ))
        
        return KamusListResponse(
            count=len(kamus_list),
            results=kamus_list
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=500, 
            detail="Database tidak terkoneksi. Pastikan MySQL server berjalan dan konfigurasi sudah benar."
        )


if __name__ == '__main__':
    import uvicorn
    
    print("="*50)
    print("CHATBOT KAMUS KUTAI - FastAPI")
    print("="*50)
    print("API Server running on: http://localhost:8000")
    print("\nAvailable Endpoints:")
    print("  Interactive Docs: http://localhost:8000/docs")
    print("  ReDoc: http://localhost:8000/redoc")
    print("\nAPI Endpoints:")
    print("  GET  /api/health                    - Health check")
    print("  POST /api/chat                      - Chat dengan bot")
    print("  GET  /api/conversations             - List semua percakapan")
    print("  GET  /api/conversations/<id>        - Detail percakapan")
    print("  DEL  /api/conversations/<id>        - Hapus percakapan")
    print("  GET  /api/kamus/search?q=<keyword>  - Cari kata dalam kamus")
    print("  GET  /api/kamus?limit=<n>           - List kata dalam kamus")
    print("="*50)
    print()
    
    uvicorn.run(app, host="0.0.0.0", port=8000)
