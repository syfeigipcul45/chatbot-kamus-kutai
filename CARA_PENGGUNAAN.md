# Cara Penggunaan Chatbot Kamus Kutai

## Fitur Utama
Chatbot ini adalah asisten kamus Bahasa Kutai yang terintegrasi dengan database MySQL dan AI Gemini. Chatbot dapat:

1. **Mencari kata dalam kamus Kutai** - Otomatis mencari kata yang relevan dari database
2. **Menerjemahkan Indonesia ke Kutai** - Membantu mencari padanan kata bahasa Indonesia dalam bahasa Kutai
3. **Menerjemahkan Kutai ke Indonesia** - Menjelaskan arti kata Kutai dalam bahasa Indonesia
4. **Menyimpan riwayat percakapan** - Semua percakapan disimpan di database MySQL

## Instalasi

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Pastikan MySQL server (MAMP) sudah berjalan

3. Konfigurasi file `.env`:
```env
# Gemini AI Configuration
GEMINI_API_KEY=your_api_key_here
MODEL_NAME=gemini-2.5-flash

# MySQL Database Configuration (MAMP)
MYSQL_HOST=localhost
MYSQL_PORT=8889
MYSQL_USER=root
MYSQL_PASSWORD=root
MYSQL_DATABASE=chatbot
```

## Menjalankan Chatbot

```bash
python3 chatbot.py
```

## Menu Aplikasi

1. **Mulai Percakapan Baru** - Memulai chat baru dengan AI
2. **Lihat Riwayat Percakapan** - Melihat semua percakapan yang pernah dilakukan
3. **Lanjutkan Percakapan** - Melanjutkan percakapan yang sudah ada
4. **Hapus Percakapan** - Menghapus riwayat percakapan
5. **Keluar** - Keluar dari aplikasi

## Contoh Percakapan

```
Anda: apa arti kata ejek dalam bahasa kutai?
Bot: Berdasarkan data kamus, arti kata ejek dalam Bahasa Kutai adalah:
     - acak (v): ejek
     - ngacak (v): mengejek

Anda: bagaimana cara mengatakan mengejek dalam bahasa kutai?
Bot: Cara mengatakan mengejek dalam Bahasa Kutai adalah:
     - ngacak (v): mengejek
```

## Struktur Database

### Tabel: conversations
- `id` - ID percakapan
- `session_id` - ID sesi
- `created_at` - Waktu pembuatan

### Tabel: messages
- `id` - ID pesan
- `conversation_id` - ID percakapan
- `role` - Peran (user/model)
- `content` - Isi pesan
- `timestamp` - Waktu pesan

### Tabel: kamus_kutai
- `id` - ID kata
- `kata_kutai` - Kata dalam bahasa Kutai
- `jenis` - Jenis kata (n=noun, v=verb, a=adjective, dll)
- `arti_id` - Arti dalam bahasa Indonesia
- `contoh` - Contoh penggunaan

## Cara Kerja Integrasi Kamus

1. User mengirim pertanyaan
2. Sistem mengekstrak kata kunci dari pertanyaan (menghilangkan stopwords)
3. Sistem mencari kata kunci di database `kamus_kutai`
4. Data kamus yang relevan dikirim ke AI sebagai context
5. AI menjawab pertanyaan berdasarkan data kamus yang diberikan
6. Percakapan disimpan ke database

## Testing

Jalankan test untuk memverifikasi integrasi:
```bash
python3 test_kamus.py
```

## Troubleshooting

### Error: Can't connect to MySQL server
- Pastikan MAMP sudah berjalan
- Periksa konfigurasi port di `.env` (default MAMP: 8889)

### Error: GEMINI_API_KEY tidak ditemukan
- Pastikan file `.env` sudah dibuat dan berisi API key yang valid

### Kata tidak ditemukan
- Pastikan kata yang dicari ada di database `kamus_kutai`
- Coba variasi kata (dengan/tanpa awalan/akhiran)
