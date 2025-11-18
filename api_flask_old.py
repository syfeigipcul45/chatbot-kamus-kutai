#!/usr/bin/env python3
"""
REST API untuk Chatbot Kamus Kutai dengan FastAPI
Menyediakan endpoints untuk chat, pencarian kamus, dan manajemen percakapan
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from database import ChatDatabase
from gemini_client import GeminiClient
import config

app = FastAPI(
    title="Chatbot Kamus Kutai API",
    description="REST API untuk chatbot kamus Bahasa Kutai dengan AI Gemini",
    version="1.0.0",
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

class MessageItem(BaseModel):
    role: str
    content: str
    timestamp: str

class KamusItem(BaseModel):
    kata_kutai: str
    jenis: str
    arti_id: str
    contoh: Optional[str]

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


@app.get("/api/health", response_model=HealthResponse, tags=["Health"])
async def health_check():
    """Health check endpoint"""
    try:
        conn = db.get_connection()
        conn.close()
        return HealthResponse(
            status="ok",
            message="API is running",
            database="connected"
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat", response_model=ChatResponse, tags=["Chat"])
async def chat(request: ChatRequest):
    """
    Chat dengan bot
    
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
        raise HTTPException(status_code=500, detail=str(e))


@app.route('/api/conversations', methods=['GET'])
def get_conversations():
    """
    Mendapatkan semua percakapan
    
    Response:
    {
        "conversations": [
            {
                "id": 1,
                "session_id": "20240101_120000",
                "created_at": "2024-01-01 12:00:00",
                "message_count": 10
            }
        ]
    }
    """
    try:
        conversations = db.get_all_conversations()
        
        result = []
        for conv_id, session_id, created_at, msg_count in conversations:
            result.append({
                'id': conv_id,
                'session_id': session_id,
                'created_at': str(created_at),
                'message_count': msg_count
            })
        
        return jsonify({'conversations': result}), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/conversations/<int:conversation_id>', methods=['GET'])
def get_conversation(conversation_id):
    """
    Mendapatkan history percakapan tertentu
    
    Response:
    {
        "conversation_id": 123,
        "messages": [
            {
                "role": "user",
                "content": "pertanyaan",
                "timestamp": "2024-01-01 12:00:00"
            }
        ]
    }
    """
    try:
        history = db.get_conversation_history(conversation_id)
        
        if not history:
            return jsonify({'error': 'Conversation not found'}), 404
        
        messages = []
        for role, content, timestamp in history:
            messages.append({
                'role': role,
                'content': content,
                'timestamp': str(timestamp)
            })
        
        return jsonify({
            'conversation_id': conversation_id,
            'messages': messages
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/conversations/<int:conversation_id>', methods=['DELETE'])
def delete_conversation(conversation_id):
    """
    Menghapus percakapan
    
    Response:
    {
        "message": "Conversation deleted successfully"
    }
    """
    try:
        db.delete_conversation(conversation_id)
        
        if conversation_id in gemini_clients:
            del gemini_clients[conversation_id]
        
        return jsonify({
            'message': 'Conversation deleted successfully'
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/kamus/search', methods=['GET'])
def search_kamus():
    """
    Mencari kata dalam kamus
    
    Query Parameters:
    - q: kata yang dicari
    
    Response:
    {
        "results": [
            {
                "kata_kutai": "nga.cak",
                "jenis": "v",
                "arti_id": "mengejek",
                "contoh": "..."
            }
        ]
    }
    """
    try:
        keyword = request.args.get('q', '')
        
        if not keyword:
            return jsonify({'error': 'Query parameter "q" is required'}), 400
        
        results = db.search_kamus(keyword)
        
        kamus_list = []
        for kata, jenis, arti, contoh in results:
            kamus_list.append({
                'kata_kutai': kata,
                'jenis': jenis,
                'arti_id': arti,
                'contoh': contoh
            })
        
        return jsonify({
            'query': keyword,
            'count': len(kamus_list),
            'results': kamus_list
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/kamus', methods=['GET'])
def get_all_kamus():
    """
    Mendapatkan semua kata dalam kamus
    
    Query Parameters:
    - limit: jumlah maksimal hasil (default: 100)
    
    Response:
    {
        "count": 100,
        "results": [...]
    }
    """
    try:
        limit = request.args.get('limit', 100, type=int)
        
        if limit > 1000:
            limit = 1000
        
        results = db.get_all_kamus(limit)
        
        kamus_list = []
        for kata, jenis, arti, contoh in results:
            kamus_list.append({
                'kata_kutai': kata,
                'jenis': jenis,
                'arti_id': arti,
                'contoh': contoh
            })
        
        return jsonify({
            'count': len(kamus_list),
            'results': kamus_list
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404


@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500


if __name__ == '__main__':
    print("="*50)
    print("CHATBOT KAMUS KUTAI - REST API")
    print("="*50)
    print("API Server running on: http://localhost:5000")
    print("\nAvailable Endpoints:")
    print("  GET  /api/health                    - Health check")
    print("  POST /api/chat                      - Chat dengan bot")
    print("  GET  /api/conversations             - List semua percakapan")
    print("  GET  /api/conversations/<id>        - Detail percakapan")
    print("  DEL  /api/conversations/<id>        - Hapus percakapan")
    print("  GET  /api/kamus/search?q=<keyword>  - Cari kata dalam kamus")
    print("  GET  /api/kamus?limit=<n>           - List kata dalam kamus")
    print("="*50)
    print()
    
    app.run(host='0.0.0.0', port=5000, debug=True)
