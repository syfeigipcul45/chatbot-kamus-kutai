#!/usr/bin/env python3
"""
Script untuk test error handling pada API
Test dengan kondisi database tidak terkoneksi
"""

import requests
import json

BASE_URL = "http://localhost:8000/api"

def print_header(text):
    print("\n" + "="*60)
    print(f"  {text}")
    print("="*60)

def print_response(response):
    print(f"Status Code: {response.status_code}")
    try:
        print(f"Response:")
        print(json.dumps(response.json(), indent=2, ensure_ascii=False))
    except:
        print(f"Response Text: {response.text}")

def test_chat_endpoint():
    print_header("TEST: Chat Endpoint Error Handling")
    
    print("\n>> Testing /api/chat dengan message biasa")
    try:
        response = requests.post(
            f"{BASE_URL}/chat",
            json={"message": "apa arti kata ejek dalam bahasa kutai?"},
            timeout=10
        )
        print_response(response)
        
        # Check response format
        if response.status_code == 200:
            data = response.json()
            if "error" in data and data["error"] == True:
                print("\n✓ Error handling bekerja dengan baik!")
                print(f"✓ Pesan error: {data.get('message')}")
            else:
                print("\n✓ Request berhasil!")
                print(f"✓ Conversation ID: {data.get('conversation_id')}")
        
    except requests.exceptions.ConnectionError:
        print("\n✗ ERROR: Tidak dapat terhubung ke API server")
        print("Pastikan api.py sudah berjalan di http://localhost:8000")
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")

def test_health_endpoint():
    print_header("TEST: Health Check Error Handling")
    
    print("\n>> Testing /api/health")
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        print_response(response)
        
        if response.status_code == 200:
            data = response.json()
            if "error" in data and data["error"] == True:
                print("\n✓ Error handling bekerja dengan baik!")
                print(f"✓ Pesan error: {data.get('message')}")
            else:
                print("\n✓ Health check berhasil!")
                print(f"✓ Database: {data.get('database')}")
        
    except requests.exceptions.ConnectionError:
        print("\n✗ ERROR: Tidak dapat terhubung ke API server")
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")

def test_kamus_search():
    print_header("TEST: Kamus Search Error Handling")
    
    print("\n>> Testing /api/kamus/search")
    try:
        response = requests.get(
            f"{BASE_URL}/kamus/search",
            params={"q": "ejek"},
            timeout=5
        )
        print_response(response)
        
        if response.status_code == 200:
            data = response.json()
            if "error" in data and data["error"] == True:
                print("\n✓ Error handling bekerja dengan baik!")
                print(f"✓ Pesan error: {data.get('message')}")
            else:
                print("\n✓ Search berhasil!")
                print(f"✓ Jumlah hasil: {data.get('count')}")
        
    except requests.exceptions.ConnectionError:
        print("\n✗ ERROR: Tidak dapat terhubung ke API server")
    except Exception as e:
        print(f"\n✗ ERROR: {str(e)}")

def main():
    print("\n" + "="*60)
    print("  TESTING ERROR HANDLING - CHATBOT KAMUS KUTAI API")
    print("="*60)
    print("\nPastikan api.py sudah berjalan di http://localhost:8000")
    print("\nTest ini akan memeriksa:")
    print("1. Format response error yang baru (status 200 dengan error flag)")
    print("2. Pesan error yang user-friendly")
    print("\nTekan Enter untuk melanjutkan...")
    input()
    
    test_health_endpoint()
    print("\n" + "-"*60)
    
    test_chat_endpoint()
    print("\n" + "-"*60)
    
    test_kamus_search()
    
    print("\n" + "="*60)
    print("  TEST SELESAI")
    print("="*60)

if __name__ == '__main__':
    main()
