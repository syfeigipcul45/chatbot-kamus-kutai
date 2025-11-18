# FastAPI - Chatbot Kamus Kutai

API telah diubah dari Flask ke **FastAPI** untuk performa yang lebih baik dan dokumentasi otomatis yang lebih lengkap.

## 🚀 Keunggulan FastAPI

- ✅ **Lebih Cepat** - Performance hingga 2-3x lebih cepat dari Flask
- ✅ **Dokumentasi Otomatis** - Swagger UI dan ReDoc built-in
- ✅ **Type Hints** - Validasi otomatis dengan Pydantic
- ✅ **Async Support** - Mendukung async/await untuk operasi non-blocking
- ✅ **Modern** - Menggunakan standard Python terbaru

## 📦 Instalasi

```bash
pip install -r requirements.txt
```

Dependencies yang diinstall:
- `fastapi==0.109.0` - Web framework
- `uvicorn[standard]==0.27.0` - ASGI server
- `pydantic==2.10.3` - Data validation

## 🏃 Menjalankan Server

```bash
# Cara 1: Python langsung
python3 api.py

# Cara 2: Uvicorn langsung  
uvicorn api:app --reload --host 0.0.0.0 --port 8000

# Cara 3: Dengan hot reload untuk development
uvicorn api:app --reload
```

Server akan berjalan di: **http://localhost:8000**

## 📚 Dokumentasi Interaktif

FastAPI menyediakan dokumentasi interaktif otomatis:

### Swagger UI (Recommended)
**http://localhost:8000/docs**

Fitur:
- Try out API langsung dari browser
- Lihat schema request/response
- Test semua endpoints
- Contoh request/response

### ReDoc
**http://localhost:8000/redoc**

Fitur:
- Dokumentasi yang lebih detail
- Layout yang lebih clean
- Cocok untuk dibaca

## 🔌 Endpoints

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/` | Root info |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc documentation |
| GET | `/api/health` | Health check |
| POST | `/api/chat` | Chat dengan bot |
| GET | `/api/conversations` | List percakapan |
| GET | `/api/conversations/{id}` | Detail percakapan |
| DELETE | `/api/conversations/{id}` | Hapus percakapan |
| GET | `/api/kamus/search` | Cari kamus |
| GET | `/api/kamus` | List kamus |

## 💡 Contoh Penggunaan

### Python dengan httpx/requests

```python
import requests

BASE_URL = "http://localhost:8000/api"

# Chat
response = requests.post(f"{BASE_URL}/chat", json={
    "message": "apa arti kata ejek dalam bahasa kutai?"
})
data = response.json()
print(f"Bot: {data['message']}")
print(f"Conversation ID: {data['conversation_id']}")

# Search kamus
response = requests.get(f"{BASE_URL}/kamus/search", params={"q": "ejek"})
data = response.json()
print(f"Found {data['count']} results")
for item in data['results']:
    print(f"- {item['kata_kutai']}: {item['arti_id']}")
```

### cURL

```bash
# Health check
curl http://localhost:8000/api/health

# Chat
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "apa arti kata ejek?"}'

# Search kamus
curl "http://localhost:8000/api/kamus/search?q=ejek"

# Get conversations
curl http://localhost:8000/api/conversations
```

### JavaScript/Fetch

```javascript
const BASE_URL = "http://localhost:8000/api";

// Chat
async function chat(message, conversationId = null) {
    const response = await fetch(`${BASE_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
            message: message,
            conversation_id: conversationId
        })
    });
    return await response.json();
}

// Contoh
chat("apa arti kata ejek?")
    .then(data => console.log(data.message));
```

## 📊 Request & Response Models

### Chat Request
```json
{
    "message": "apa arti kata ejek?",
    "conversation_id": null  // optional
}
```

### Chat Response
```json
{
    "conversation_id": 123,
    "message": "Berdasarkan data kamus...",
    "kamus_found": true,
    "timestamp": "2024-01-01 12:00:00"
}
```

### Kamus Search Response
```json
{
    "query": "ejek",
    "count": 3,
    "results": [
        {
            "kata_kutai": "a.cak",
            "jenis": "v",
            "arti_id": "ejek",
            "contoh": null
        }
    ]
}
```

## 🧪 Testing

FastAPI memiliki test client built-in:

```python
from fastapi.testclient import TestClient
from api import app

client = TestClient(app)

# Test health check
response = client.get("/api/health")
assert response.status_code == 200
assert response.json()["status"] == "ok"

# Test chat
response = client.post("/api/chat", json={
    "message": "apa arti ejek?"
})
assert response.status_code == 200
data = response.json()
assert "conversation_id" in data
```

## 🔧 Configuration

API menggunakan konfigurasi dari `config.py` dan `.env`:

```env
# Gemini AI
GEMINI_API_KEY=your_api_key
MODEL_NAME=gemini-2.5-flash

# MySQL Database
MYSQL_HOST=localhost
MYSQL_PORT=8889
MYSQL_USER=root
MYSQL_PASSWORD=root
MYSQL_DATABASE=chatbot
```

## ⚡ Performance Tips

1. **Async Operations**: FastAPI mendukung async, tapi saat ini menggunakan sync karena MySQL connector
2. **Connection Pooling**: Bisa ditambahkan untuk performa lebih baik
3. **Caching**: Pertimbangkan Redis untuk cache kamus
4. **Rate Limiting**: Tambahkan slowapi untuk rate limiting

## 📈 Perbandingan Flask vs FastAPI

| Feature | Flask | FastAPI |
|---------|-------|---------|
| Performance | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ |
| Documentation | Manual | Otomatis |
| Validation | Manual | Otomatis |
| Async Support | ❌ | ✅ |
| Type Hints | Optional | Required |
| Learning Curve | Mudah | Sedang |

## 🐛 Troubleshooting

### Error: Port already in use
```bash
# Cari process yang menggunakan port 8000
lsof -i :8000

# Kill process
kill -9 <PID>

# Atau gunakan port lain
uvicorn api:app --port 8001
```

### Error: Module not found
```bash
# Install ulang dependencies
pip install -r requirements.txt
```

### Error: MySQL connection failed
- Pastikan MAMP sudah running
- Cek kredensial di `.env`
- Test koneksi manual

## 📝 Migration dari Flask

Jika Anda sudah menggunakan Flask API sebelumnya:

1. **Endpoints sama** - URL endpoints tidak berubah
2. **Port berbeda** - Flask: 5000, FastAPI: 8000
3. **Response format sama** - JSON structure sama
4. **Breaking changes**: None - API kompatibel

Backup Flask version tersimpan di `api_flask_old.py`

## 🎯 Next Steps

1. **Load Testing** - Test performa dengan tools seperti `locust` atau `k6`
2. **Authentication** - Tambahkan JWT authentication
3. **Rate Limiting** - Batasi request per user
4. **Monitoring** - Tambahkan logging dan monitoring
5. **Deployment** - Deploy ke cloud (AWS, GCP, Azure)

---

**Dokumentasi lengkap**: http://localhost:8000/docs (setelah server running)
