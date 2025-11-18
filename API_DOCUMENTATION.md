# API Documentation - Chatbot Kamus Kutai

REST API untuk mengakses chatbot kamus Bahasa Kutai.

## Base URL
```
http://localhost:5000/api
```

## Authentication
Saat ini API tidak memerlukan authentication (dapat ditambahkan di masa depan).

---

## Endpoints

### 1. Health Check

**GET** `/api/health`

Memeriksa status API dan koneksi database.

**Response:**
```json
{
    "status": "ok",
    "message": "API is running",
    "database": "connected"
}
```

---

### 2. Chat dengan Bot

**POST** `/api/chat`

Mengirim pesan ke chatbot dan mendapatkan respons.

**Request Body:**
```json
{
    "message": "apa arti kata ejek dalam bahasa kutai?",
    "conversation_id": 123  // optional, untuk melanjutkan percakapan
}
```

**Response:**
```json
{
    "conversation_id": 123,
    "message": "Berdasarkan data kamus, arti kata ejek dalam Bahasa Kutai adalah: acak (v): ejek",
    "kamus_found": true,
    "timestamp": "2024-01-01 12:00:00"
}
```

**Status Codes:**
- `200` - Success
- `400` - Bad request (message tidak diberikan)
- `500` - Internal server error

---

### 3. List Semua Percakapan

**GET** `/api/conversations`

Mendapatkan daftar semua percakapan.

**Response:**
```json
{
    "conversations": [
        {
            "id": 1,
            "session_id": "20240101_120000",
            "created_at": "2024-01-01 12:00:00",
            "message_count": 10
        },
        {
            "id": 2,
            "session_id": "20240101_130000",
            "created_at": "2024-01-01 13:00:00",
            "message_count": 5
        }
    ]
}
```

---

### 4. Detail Percakapan

**GET** `/api/conversations/<conversation_id>`

Mendapatkan detail dan history dari percakapan tertentu.

**Example:** `GET /api/conversations/123`

**Response:**
```json
{
    "conversation_id": 123,
    "messages": [
        {
            "role": "user",
            "content": "apa arti kata ejek?",
            "timestamp": "2024-01-01 12:00:00"
        },
        {
            "role": "model",
            "content": "Berdasarkan data kamus...",
            "timestamp": "2024-01-01 12:00:05"
        }
    ]
}
```

**Status Codes:**
- `200` - Success
- `404` - Conversation not found
- `500` - Internal server error

---

### 5. Hapus Percakapan

**DELETE** `/api/conversations/<conversation_id>`

Menghapus percakapan tertentu.

**Example:** `DELETE /api/conversations/123`

**Response:**
```json
{
    "message": "Conversation deleted successfully"
}
```

**Status Codes:**
- `200` - Success
- `500` - Internal server error

---

### 6. Cari Kata dalam Kamus

**GET** `/api/kamus/search?q=<keyword>`

Mencari kata dalam kamus Kutai.

**Query Parameters:**
- `q` (required) - Kata kunci pencarian

**Example:** `GET /api/kamus/search?q=ejek`

**Response:**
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
        },
        {
            "kata_kutai": "nga.cak",
            "jenis": "v",
            "arti_id": "mengejek",
            "contoh": null
        },
        {
            "kata_kutai": "u.luk.an, o.lok.an",
            "jenis": "n",
            "arti_id": "olokan; ejekan",
            "contoh": null
        }
    ]
}
```

**Status Codes:**
- `200` - Success
- `400` - Bad request (query parameter tidak diberikan)
- `500` - Internal server error

---

### 7. List Kata dalam Kamus

**GET** `/api/kamus?limit=<n>`

Mendapatkan daftar kata dalam kamus.

**Query Parameters:**
- `limit` (optional) - Jumlah maksimal hasil (default: 100, max: 1000)

**Example:** `GET /api/kamus?limit=10`

**Response:**
```json
{
    "count": 10,
    "results": [
        {
            "kata_kutai": "a.cak",
            "jenis": "v",
            "arti_id": "ejek",
            "contoh": null
        },
        ...
    ]
}
```

---

## Jenis Kata (Field `jenis`)

- `n` - noun (kata benda)
- `v` - verb (kata kerja)
- `a` - adjective (kata sifat)
- `p` - preposisi
- `adv` - adverb (kata keterangan)
- `num` - numeral (bilangan)
- `pron` - pronoun (kata ganti)

---

## Error Responses

Semua error menggunakan format berikut:

```json
{
    "error": "Error message description"
}
```

**Common Error Status Codes:**
- `400` - Bad Request
- `404` - Not Found
- `500` - Internal Server Error

---

## Contoh Penggunaan dengan cURL

### Health Check
```bash
curl http://localhost:5000/api/health
```

### Chat
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "apa arti kata ejek dalam bahasa kutai?"}'
```

### Melanjutkan Chat
```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "bagaimana contoh penggunaannya?", "conversation_id": 1}'
```

### Cari Kamus
```bash
curl "http://localhost:5000/api/kamus/search?q=ejek"
```

### List Percakapan
```bash
curl http://localhost:5000/api/conversations
```

### Detail Percakapan
```bash
curl http://localhost:5000/api/conversations/1
```

### Hapus Percakapan
```bash
curl -X DELETE http://localhost:5000/api/conversations/1
```

---

## Contoh Penggunaan dengan Python

```python
import requests

BASE_URL = "http://localhost:5000/api"

# Chat dengan bot
response = requests.post(f"{BASE_URL}/chat", json={
    "message": "apa arti kata ejek dalam bahasa kutai?"
})
data = response.json()
print(f"Bot: {data['message']}")
conversation_id = data['conversation_id']

# Melanjutkan chat
response = requests.post(f"{BASE_URL}/chat", json={
    "message": "bagaimana contoh penggunaannya?",
    "conversation_id": conversation_id
})
print(f"Bot: {response.json()['message']}")

# Cari kamus
response = requests.get(f"{BASE_URL}/kamus/search", params={"q": "ejek"})
results = response.json()
print(f"Ditemukan {results['count']} kata")
```

---

## Contoh Penggunaan dengan JavaScript/Fetch

```javascript
const BASE_URL = "http://localhost:5000/api";

// Chat dengan bot
async function chat(message, conversationId = null) {
    const response = await fetch(`${BASE_URL}/chat`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            message: message,
            conversation_id: conversationId
        })
    });
    
    const data = await response.json();
    return data;
}

// Cari kamus
async function searchKamus(keyword) {
    const response = await fetch(`${BASE_URL}/kamus/search?q=${keyword}`);
    const data = await response.json();
    return data;
}

// Contoh penggunaan
chat("apa arti kata ejek dalam bahasa kutai?")
    .then(data => {
        console.log("Bot:", data.message);
        console.log("Conversation ID:", data.conversation_id);
    });
```

---

## Rate Limiting

Saat ini tidak ada rate limiting. Untuk production, disarankan menambahkan rate limiting untuk mencegah abuse.

## CORS

API mendukung CORS untuk semua origin. Untuk production, disarankan membatasi origin yang diizinkan.

## Menjalankan API Server

```bash
# Install dependencies
pip install -r requirements.txt

# Jalankan server
python3 api.py
```

Server akan berjalan di `http://localhost:5000`
