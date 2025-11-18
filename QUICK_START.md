# Quick Start Guide - Chatbot Kamus Kutai API (FastAPI)

## 🚀 Cara Cepat Menjalankan API

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Pastikan MySQL (MAMP) Sudah Berjalan
- Buka MAMP
- Start servers
- Database: `chatbot` sudah ada

### 3. Jalankan API Server
```bash
# Cara 1: Python langsung
python3 api.py

# Cara 2: Uvicorn (dengan hot reload)
uvicorn api:app --reload
```

Server akan berjalan di: **http://localhost:8000**

### 4. Akses Dokumentasi Interaktif
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

---

## 📝 Test API dengan cURL

### Health Check
```bash
curl http://localhost:8000/api/health
```

### Chat dengan Bot
```bash
curl -X POST http://localhost:8000/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "apa arti kata ejek dalam bahasa kutai?"}'
```

### Cari Kamus
```bash
curl "http://localhost:8000/api/kamus/search?q=ejek"
```

---

## 🐍 Test API dengan Python

```python
import requests

BASE_URL = "http://localhost:8000/api"

# Chat
response = requests.post(f"{BASE_URL}/chat", json={
    "message": "apa arti kata ejek dalam bahasa kutai?"
})
print(response.json())
```

Atau jalankan script test:
```bash
python3 example_client.py
```

## 🌐 Test dengan Browser (Swagger UI)

Buka browser dan akses: **http://localhost:8000/docs**

Di Swagger UI Anda bisa:
1. ✅ Lihat semua endpoints
2. ✅ Test API langsung dari browser
3. ✅ Lihat schema request/response
4. ✅ No coding required!

---

## 📚 Dokumentasi Lengkap

- **API Documentation**: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)
- **Cara Penggunaan Chatbot**: [CARA_PENGGUNAAN.md](CARA_PENGGUNAAN.md)
- **README**: [README.md](README.md)

---

## ⚡ Endpoints Penting

| Method | Endpoint | Deskripsi |
|--------|----------|-----------|
| GET | `/api/health` | Health check |
| POST | `/api/chat` | Chat dengan bot |
| GET | `/api/kamus/search?q=<keyword>` | Cari kamus |
| GET | `/api/conversations` | List percakapan |

---

## 🔧 Troubleshooting

**Error: Can't connect to MySQL**
- Pastikan MAMP sudah berjalan
- Cek port 8889 di file `.env`

**Error: Port 5000 already in use**
- Hentikan aplikasi lain yang menggunakan port 5000
- Atau ubah port di `api.py`: `app.run(port=5001)`

**Error: GEMINI_API_KEY not found**
- Pastikan file `.env` ada dan berisi API key yang valid

---

## 💡 Tips

- Gunakan **Postman** atau **Insomnia** untuk test API lebih mudah
- Enable CORS sudah aktif, bisa langsung digunakan dari web app
- API menyimpan conversation_id, gunakan untuk melanjutkan chat
- Limit pencarian kamus max 1000 hasil

---

Selamat mencoba! 🎉
