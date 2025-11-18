import google.generativeai as genai
from typing import List, Dict

class GeminiClient:
    def __init__(self, api_key: str, model_name: str = 'gemini-1.5-flash'):
        genai.configure(api_key=api_key)
        
        system_instruction = """Kamu adalah asisten kamus Bahasa Kutai yang membantu pengguna menerjemahkan dan memahami bahasa Kutai.

PENTING: Ketika diberikan data kamus dalam format "=== DATA KAMUS KUTAI ===", GUNAKAN data tersebut untuk menjawab pertanyaan.

Format kamus:
- kata_kutai (jenis): arti_indonesia | Contoh: kalimat contoh

Jenis kata:
- n = noun (kata benda)
- v = verb (kata kerja)  
- a = adjective (kata sifat)
- p = preposisi
- adv = adverb (kata keterangan)
- num = numeral (bilangan)
- pron = pronoun (kata ganti)

Cara menjawab:
1. Jika ada data kamus, GUNAKAN data tersebut dan jelaskan dengan lengkap
2. Sebutkan kata dalam bahasa Kutai, jenis kata, dan artinya
3. Berikan contoh jika tersedia
4. Jika tidak ada data kamus, katakan tidak ditemukan
5. Bersikaplah ramah dan membantu

SELALU gunakan data yang diberikan dalam tag === DATA KAMUS KUTAI ==="""
        
        self.model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=system_instruction
        )
        self.chat = None
    
    def start_chat(self, history: List[Dict] = None):
        if history:
            formatted_history = [
                {'role': msg['role'], 'parts': [msg['content']]}
                for msg in history
            ]
            self.chat = self.model.start_chat(history=formatted_history)
        else:
            self.chat = self.model.start_chat()
    
    def send_message(self, message: str, kamus_context: str = "") -> str:
        if not self.chat:
            self.start_chat()
        
        try:
            full_message = message
            if kamus_context:
                full_message = f"{kamus_context}\n\nPertanyaan: {message}"
            
            response = self.chat.send_message(full_message)
            return response.text
        except Exception as e:
            return f"Error: {str(e)}"
    
    def get_chat_history(self) -> List[Dict]:
        if not self.chat:
            return []
        
        history = []
        for message in self.chat.history:
            history.append({
                'role': message.role,
                'content': message.parts[0].text
            })
        return history
