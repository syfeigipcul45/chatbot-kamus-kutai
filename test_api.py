#!/usr/bin/env python3
"""
Script untuk test API endpoints
Jalankan api.py terlebih dahulu sebelum menjalankan script ini
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000/api"

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def print_response(response):
    print(f"Status Code: {response.status_code}")
    print(f"Response:")
    print(json.dumps(response.json(), indent=2, ensure_ascii=False))

def test_health_check():
    print_header("TEST 1: Health Check")
    response = requests.get(f"{BASE_URL}/health")
    print_response(response)
    return response.status_code == 200

def test_search_kamus():
    print_header("TEST 2: Search Kamus")
    response = requests.get(f"{BASE_URL}/kamus/search", params={"q": "ejek"})
    print_response(response)
    return response.status_code == 200

def test_chat():
    print_header("TEST 3: Chat dengan Bot")
    
    # Chat pertama
    print("\n>> Chat 1: Pertanyaan baru")
    response = requests.post(f"{BASE_URL}/chat", json={
        "message": "apa arti kata ejek dalam bahasa kutai?"
    })
    print_response(response)
    
    if response.status_code != 200:
        return False
    
    conversation_id = response.json()['conversation_id']
    print(f"\n✓ Conversation ID: {conversation_id}")
    
    time.sleep(2)
    
    # Chat kedua (melanjutkan)
    print("\n>> Chat 2: Melanjutkan percakapan")
    response = requests.post(f"{BASE_URL}/chat", json={
        "message": "bagaimana cara menggunakannya dalam kalimat?",
        "conversation_id": conversation_id
    })
    print_response(response)
    
    return response.status_code == 200

def test_get_conversations():
    print_header("TEST 4: Get All Conversations")
    response = requests.get(f"{BASE_URL}/conversations")
    print_response(response)
    return response.status_code == 200

def test_get_conversation_detail():
    print_header("TEST 5: Get Conversation Detail")
    
    # Ambil conversation pertama
    response = requests.get(f"{BASE_URL}/conversations")
    conversations = response.json()['conversations']
    
    if not conversations:
        print("Tidak ada conversation untuk ditest")
        return True
    
    conv_id = conversations[0]['id']
    print(f"\n>> Testing conversation ID: {conv_id}")
    
    response = requests.get(f"{BASE_URL}/conversations/{conv_id}")
    print_response(response)
    return response.status_code == 200

def test_get_kamus_list():
    print_header("TEST 6: Get Kamus List")
    response = requests.get(f"{BASE_URL}/kamus", params={"limit": 5})
    print_response(response)
    return response.status_code == 200

def main():
    print("\n" + "="*60)
    print("  TESTING CHATBOT KAMUS KUTAI API")
    print("="*60)
    print("\nPastikan api.py sudah berjalan di http://localhost:5000")
    print("Tekan Enter untuk melanjutkan...")
    input()
    
    results = []
    
    try:
        results.append(("Health Check", test_health_check()))
        time.sleep(1)
        
        results.append(("Search Kamus", test_search_kamus()))
        time.sleep(1)
        
        results.append(("Chat", test_chat()))
        time.sleep(1)
        
        results.append(("Get Conversations", test_get_conversations()))
        time.sleep(1)
        
        results.append(("Get Conversation Detail", test_get_conversation_detail()))
        time.sleep(1)
        
        results.append(("Get Kamus List", test_get_kamus_list()))
        
    except requests.exceptions.ConnectionError:
        print("\n" + "="*60)
        print("ERROR: Tidak dapat terhubung ke API server")
        print("Pastikan api.py sudah berjalan di http://localhost:5000")
        print("="*60)
        return
    
    # Summary
    print("\n" + "="*60)
    print("  TEST SUMMARY")
    print("="*60)
    
    for test_name, result in results:
        status = "✓ PASS" if result else "✗ FAIL"
        print(f"{status} - {test_name}")
    
    passed = sum(1 for _, result in results if result)
    total = len(results)
    
    print("\n" + "="*60)
    print(f"  Result: {passed}/{total} tests passed")
    print("="*60)

if __name__ == '__main__':
    main()
