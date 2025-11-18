import mysql.connector
from datetime import datetime
from typing import List, Tuple

class ChatDatabase:
    def __init__(self, host: str, user: str, password: str, database: str, port: int = 8889):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self.init_database()
    
    def get_connection(self):
        return mysql.connector.connect(
            host=self.host,
            port=self.port,
            user=self.user,
            password=self.password,
            database=self.database
        )
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS conversations (
                id INT AUTO_INCREMENT PRIMARY KEY,
                session_id VARCHAR(255) NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                id INT AUTO_INCREMENT PRIMARY KEY,
                conversation_id INT,
                role VARCHAR(50) NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (conversation_id) REFERENCES conversations(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_conversation(self, session_id: str) -> int:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO conversations (session_id) VALUES (%s)', (session_id,))
        conversation_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return conversation_id
    
    def save_message(self, conversation_id: int, role: str, content: str):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO messages (conversation_id, role, content) VALUES (%s, %s, %s)',
            (conversation_id, role, content)
        )
        conn.commit()
        conn.close()
    
    def get_conversation_history(self, conversation_id: int) -> List[Tuple]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'SELECT role, content, timestamp FROM messages WHERE conversation_id = %s ORDER BY timestamp',
            (conversation_id,)
        )
        messages = cursor.fetchall()
        conn.close()
        return messages
    
    def get_all_conversations(self) -> List[Tuple]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT c.id, c.session_id, c.created_at, COUNT(m.id) as message_count
            FROM conversations c
            LEFT JOIN messages m ON c.id = m.conversation_id
            GROUP BY c.id, c.session_id, c.created_at
            ORDER BY c.created_at DESC
        ''')
        conversations = cursor.fetchall()
        conn.close()
        return conversations
    
    def delete_conversation(self, conversation_id: int):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('DELETE FROM messages WHERE conversation_id = %s', (conversation_id,))
        cursor.execute('DELETE FROM conversations WHERE id = %s', (conversation_id,))
        conn.commit()
        conn.close()
    
    def search_kamus(self, keyword: str) -> List[Tuple]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT kata_kutai, jenis, arti_id, contoh 
            FROM kamus_kutai 
            WHERE kata_kutai LIKE %s OR arti_id LIKE %s
            LIMIT 10
        ''', (f'%{keyword}%', f'%{keyword}%'))
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_all_kamus(self, limit: int = 100) -> List[Tuple]:
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT kata_kutai, jenis, arti_id, contoh 
            FROM kamus_kutai 
            LIMIT %s
        ''', (limit,))
        results = cursor.fetchall()
        conn.close()
        return results
    
    def get_kamus_context(self, user_message: str) -> str:
        stopwords = {'apa', 'arti', 'kata', 'dalam', 'bahasa', 'kutai', 'yang', 'artinya', 
                     'cara', 'mengatakan', 'bagaimana', 'gimana', 'tolong', 'cari', 'carikan'}
        
        words = user_message.lower().replace('?', ' ').split()
        
        results = []
        seen_kata = set()
        
        for word in words:
            cleaned_word = word.strip('.,!?;:')
            if len(cleaned_word) > 2 and cleaned_word not in stopwords:
                kamus_data = self.search_kamus(cleaned_word)
                for data in kamus_data:
                    kata = data[0]
                    if kata not in seen_kata:
                        seen_kata.add(kata)
                        results.append(data)
        
        if not results:
            return ""
        
        context = "\n=== DATA KAMUS KUTAI ===\n"
        for kata, jenis, arti, contoh in results[:5]:
            context += f"- {kata} ({jenis}): {arti}"
            if contoh:
                context += f" | Contoh: {contoh}"
            context += "\n"
        
        return context
