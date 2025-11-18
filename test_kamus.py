#!/usr/bin/env python3
"""Script untuk test integrasi kamus dengan chatbot"""

from database import ChatDatabase
from gemini_client import GeminiClient
import config

print("=== TEST INTEGRASI KAMUS CHATBOT ===\n")

db = ChatDatabase(
    config.MYSQL_HOST,
    config.MYSQL_USER,
    config.MYSQL_PASSWORD,
    config.MYSQL_DATABASE,
    config.MYSQL_PORT
)

gemini = GeminiClient(config.GEMINI_API_KEY, config.MODEL_NAME)
gemini.start_chat()

test_questions = [
    "apa arti kata ejek dalam bahasa kutai?",
    "bagaimana cara mengatakan mengejek dalam bahasa kutai?",
    "apa artinya nga.cak?"
]

print("Menguji beberapa pertanyaan tentang kamus Kutai:\n")

for i, question in enumerate(test_questions, 1):
    print(f"Test {i}: {question}")
    
    kamus_context = db.get_kamus_context(question)
    if kamus_context:
        print(f"Context ditemukan: {len(kamus_context)} karakter")
    else:
        print("Tidak ada context dari kamus")
    
    response = gemini.send_message(question, kamus_context)
    print(f"Jawaban: {response}\n")
    print("-" * 70 + "\n")

print("✓ Test selesai!")
