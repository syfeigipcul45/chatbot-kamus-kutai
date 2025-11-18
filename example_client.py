#!/usr/bin/env python3
"""
Contoh client sederhana untuk menggunakan Chatbot Kamus Kutai API
"""

import requests
import sys

BASE_URL = "http://localhost:8000/api"

class ChatbotClient:
    def __init__(self, base_url=BASE_URL):
        self.base_url = base_url
        self.conversation_id = None
    
    def health_check(self):
        """Memeriksa status API"""
        try:
            response = requests.get(f"{self.base_url}/health")
            return response.json()
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def chat(self, message):
        """Mengirim pesan ke chatbot"""
        try:
            data = {"message": message}
            if self.conversation_id:
                data["conversation_id"] = self.conversation_id
            
            response = requests.post(f"{self.base_url}/chat", json=data)
            result = response.json()
            
            if 'conversation_id' in result:
                self.conversation_id = result['conversation_id']
            
            return result
        except Exception as e:
            return {"error": str(e)}
    
    def search_kamus(self, keyword):
        """Mencari kata dalam kamus"""
        try:
            response = requests.get(f"{self.base_url}/kamus/search", params={"q": keyword})
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_conversations(self):
        """Mendapatkan daftar semua percakapan"""
        try:
            response = requests.get(f"{self.base_url}/conversations")
            return response.json()
        except Exception as e:
            return {"error": str(e)}
    
    def get_conversation_detail(self, conversation_id):
        """Mendapatkan detail percakapan"""
        try:
            response = requests.get(f"{self.base_url}/conversations/{conversation_id}")
            return response.json()
        except Exception as e:
            return {"error": str(e)}


def main():
    """Contoh penggunaan client"""
    
    print("="*60)
    print("  CONTOH PENGGUNAAN CHATBOT KAMUS KUTAI API")
    print("="*60)
    
    client = ChatbotClient()
    
    # 1. Health check
    print("\n1. Memeriksa status API...")
    health = client.health_check()
    if health.get('status') == 'ok':
        print("   ✓ API berjalan dengan baik")
    else:
        print("   ✗ API tidak dapat diakses")
        print("   Pastikan server API sudah berjalan (python3 api.py)")
        sys.exit(1)
    
    # 2. Mencari kata dalam kamus
    print("\n2. Mencari kata 'ejek' dalam kamus...")
    result = client.search_kamus("ejek")
    if 'results' in result:
        print(f"   Ditemukan {result['count']} hasil:")
        for item in result['results'][:3]:
            print(f"   - {item['kata_kutai']} ({item['jenis']}): {item['arti_id']}")
    
    # 3. Chat dengan bot
    print("\n3. Chat dengan bot...")
    
    print("\n   >> User: apa arti kata ejek dalam bahasa kutai?")
    response = client.chat("apa arti kata ejek dalam bahasa kutai?")
    if 'message' in response:
        print(f"   << Bot: {response['message'][:200]}...")
        print(f"   [Conversation ID: {response['conversation_id']}]")
    
    print("\n   >> User: bagaimana contoh penggunaannya?")
    response = client.chat("bagaimana contoh penggunaannya?")
    if 'message' in response:
        print(f"   << Bot: {response['message'][:200]}...")
    
    # 4. Lihat riwayat percakapan
    print("\n4. Melihat riwayat percakapan...")
    conversations = client.get_conversations()
    if 'conversations' in conversations:
        print(f"   Total percakapan: {len(conversations['conversations'])}")
        if conversations['conversations']:
            latest = conversations['conversations'][0]
            print(f"   Percakapan terakhir: ID {latest['id']} - {latest['message_count']} pesan")
    
    print("\n" + "="*60)
    print("  DEMO SELESAI")
    print("="*60)


if __name__ == '__main__':
    main()
