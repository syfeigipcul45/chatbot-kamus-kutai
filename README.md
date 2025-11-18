# Chatbot Kamus Kutai

Chatbot AI untuk kamus Bahasa Kutai dengan integrasi database MySQL dan REST API.

## Fitur

- ✅ Chat dengan AI Gemini untuk terjemahan Bahasa Kutai
- ✅ Integrasi database MySQL (kamus 2225+ kata)
- ✅ Riwayat percakapan tersimpan
- ✅ REST API untuk integrasi dengan aplikasi lain
- ✅ Pencarian kamus otomatis berdasarkan konteks
- ✅ CLI chatbot interaktif
- ✅ CORS enabled untuk web apps

## Struktur Project

```
├── api.py                  # REST API server (Flask)
├── chatbot.py              # CLI chatbot aplikasi
├── database.py             # Database handler (MySQL)
├── gemini_client.py        # Google Gemini AI client
├── config.py               # Konfigurasi
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables
├── test_kamus.py          # Test integrasi kamus
├── test_api.py            # Test API endpoints
├── example_client.py      # Contoh penggunaan API
├── run_api.sh             # Script untuk menjalankan API
├── API_DOCUMENTATION.md   # Dokumentasi API lengkap
└── CARA_PENGGUNAAN.md     # Panduan penggunaan chatbot
```

## Instalasi

### 1. Clone Repository

```bash
git clone <repository-url>
cd Chatbot-kamus
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Setup Database

Pastikan MySQL server (MAMP/XAMPP) sudah berjalan dengan:
- Database: `chatbot`
- Port: `8889` (MAMP default) atau sesuaikan
- User: `root`
- Password: `root` (atau sesuaikan)

### 4. Konfigurasi Environment

Buat file `.env`:

```env
# Gemini AI Configuration
GEMINI_API_KEY=your_gemini_api_key_here
MODEL_NAME=gemini-2.5-flash

# MySQL Database Configuration (MAMP)
MYSQL_HOST=localhost
MYSQL_PORT=8889
MYSQL_USER=root
MYSQL_PASSWORD=root
MYSQL_DATABASE=chatbot
```

## Penggunaan

### Mode 1: CLI Chatbot

```bash
python3 chatbot.py
```

Menu interaktif:
1. Mulai Percakapan Baru
2. Lihat Riwayat Percakapan
3. Lanjutkan Percakapan
4. Hapus Percakapan
5. Keluar

### Mode 2: REST API Server (FastAPI)

```bash
# Jalankan API server
python3 api.py

# Atau dengan uvicorn
uvicorn api:app --reload --host 0.0.0.0 --port 8000
```

API akan berjalan di `http://localhost:8000`

**📚 Dokumentasi Interaktif:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

#### API Endpoints:

- `GET /api/health` - Health check
- `POST /api/chat` - Chat dengan bot
- `GET /api/conversations` - List percakapan
- `GET /api/conversations/<id>` - Detail percakapan
- `DELETE /api/conversations/<id>` - Hapus percakapan
- `GET /api/kamus/search?q=<keyword>` - Cari kamus
- `GET /api/kamus?limit=<n>` - List kamus

📖 Dokumentasi lengkap: [API_DOCUMENTATION.md](API_DOCUMENTATION.md)

## Database Schema

### Table: conversations
- `id` - Primary key
- `session_id` - Identifier sesi
- `created_at` - Timestamp pembuatan

### Table: messages
- `id` - Primary key
- `conversation_id` - Foreign key ke conversations
- `role` - Role pengirim (user/model)
- `content` - Isi pesan
- `timestamp` - Waktu pesan dikirim

## Konfigurasi

Edit file `.env` untuk mengubah konfigurasi:

```
GEMINI_API_KEY=your_api_key
DATABASE_PATH=chatbot_history.db
MODEL_NAME=gemini-1.5-flash
```

## Dependencies

- `google-generativeai` - SDK Gemini AI
- `python-dotenv` - Untuk load environment variables
- `colorama` - Untuk colored terminal output

## Troubleshooting

### Error: GEMINI_API_KEY tidak ditemukan
- Pastikan file `.env` sudah dibuat dan berisi API key yang valid

### Error saat install dependencies
- Pastikan Python versi 3.10+ terinstall
- Coba: `pip install --upgrade pip` kemudian install ulang requirements

### Database error
- Pastikan folder project memiliki permission write
- File database akan otomatis dibuat saat pertama kali dijalankan

## Lisensi

MIT License

## Author

Developed with ❤️ using Python and Gemini AI
