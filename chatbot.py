import sys
from datetime import datetime
from colorama import init, Fore, Style
from database import ChatDatabase
from gemini_client import GeminiClient
import config

init(autoreset=True)

class ChatbotApp:
    def __init__(self):
        if not config.GEMINI_API_KEY:
            print(f"{Fore.RED}Error: GEMINI_API_KEY tidak ditemukan. Silakan set di file .env")
            sys.exit(1)
        
        try:
            self.db = ChatDatabase(
                config.MYSQL_HOST,
                config.MYSQL_USER,
                config.MYSQL_PASSWORD,
                config.MYSQL_DATABASE,
                config.MYSQL_PORT
            )
        except Exception as e:
            print(f"{Fore.RED}Error koneksi ke database MySQL: {str(e)}")
            print(f"{Fore.YELLOW}Pastikan MySQL server berjalan dan konfigurasi di .env sudah benar")
            sys.exit(1)
        
        self.gemini = GeminiClient(config.GEMINI_API_KEY, config.MODEL_NAME)
        self.current_conversation_id = None
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def print_menu(self):
        print(f"\n{Fore.CYAN}{'='*50}")
        print(f"{Fore.CYAN}CHATBOT GEMINI AI - Menu Utama")
        print(f"{Fore.CYAN}{'='*50}")
        print(f"{Fore.YELLOW}1. {Fore.WHITE}Mulai Percakapan Baru")
        print(f"{Fore.YELLOW}2. {Fore.WHITE}Lihat Riwayat Percakapan")
        print(f"{Fore.YELLOW}3. {Fore.WHITE}Lanjutkan Percakapan")
        print(f"{Fore.YELLOW}4. {Fore.WHITE}Hapus Percakapan")
        print(f"{Fore.YELLOW}5. {Fore.WHITE}Keluar")
        print(f"{Fore.CYAN}{'='*50}")
    
    def start_new_conversation(self):
        self.current_conversation_id = self.db.create_conversation(self.session_id)
        self.gemini.start_chat()
        print(f"\n{Fore.GREEN}✓ Percakapan baru dimulai (ID: {self.current_conversation_id})")
        print(f"{Fore.CYAN}Ketik 'keluar' untuk kembali ke menu utama\n")
        self.chat_loop()
    
    def chat_loop(self):
        while True:
            try:
                user_input = input(f"{Fore.GREEN}Anda: {Style.RESET_ALL}")
                
                if user_input.lower() in ['keluar', 'exit', 'quit']:
                    print(f"{Fore.YELLOW}Kembali ke menu utama...")
                    break
                
                if not user_input.strip():
                    continue
                
                self.db.save_message(self.current_conversation_id, 'user', user_input)
                
                kamus_context = self.db.get_kamus_context(user_input)
                
                response = self.gemini.send_message(user_input, kamus_context)
                
                self.db.save_message(self.current_conversation_id, 'model', response)
                
                print(f"{Fore.BLUE}Bot: {Style.RESET_ALL}{response}\n")
                
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Kembali ke menu utama...")
                break
            except Exception as e:
                print(f"{Fore.RED}Error: {str(e)}")
    
    def view_conversations(self):
        conversations = self.db.get_all_conversations()
        
        if not conversations:
            print(f"\n{Fore.YELLOW}Tidak ada riwayat percakapan.")
            return
        
        print(f"\n{Fore.CYAN}{'='*70}")
        print(f"{Fore.CYAN}RIWAYAT PERCAKAPAN")
        print(f"{Fore.CYAN}{'='*70}")
        
        for conv in conversations:
            conv_id, session_id, created_at, msg_count = conv
            print(f"{Fore.YELLOW}ID: {Fore.WHITE}{conv_id} | "
                  f"{Fore.YELLOW}Session: {Fore.WHITE}{session_id} | "
                  f"{Fore.YELLOW}Dibuat: {Fore.WHITE}{created_at} | "
                  f"{Fore.YELLOW}Pesan: {Fore.WHITE}{msg_count}")
        
        print(f"{Fore.CYAN}{'='*70}")
    
    def continue_conversation(self):
        self.view_conversations()
        
        try:
            conv_id = int(input(f"\n{Fore.GREEN}Masukkan ID percakapan: {Style.RESET_ALL}"))
            
            history = self.db.get_conversation_history(conv_id)
            
            if not history:
                print(f"{Fore.RED}Percakapan tidak ditemukan.")
                return
            
            formatted_history = []
            print(f"\n{Fore.CYAN}{'='*70}")
            print(f"{Fore.CYAN}RIWAYAT CHAT")
            print(f"{Fore.CYAN}{'='*70}")
            
            for role, content, timestamp in history:
                color = Fore.GREEN if role == 'user' else Fore.BLUE
                label = "Anda" if role == 'user' else "Bot"
                print(f"{color}{label}: {Style.RESET_ALL}{content}")
                print(f"{Fore.LIGHTBLACK_EX}[{timestamp}]\n")
                
                formatted_history.append({'role': role, 'content': content})
            
            print(f"{Fore.CYAN}{'='*70}")
            
            self.current_conversation_id = conv_id
            self.gemini.start_chat(formatted_history)
            
            print(f"\n{Fore.GREEN}✓ Melanjutkan percakapan...")
            print(f"{Fore.CYAN}Ketik 'keluar' untuk kembali ke menu utama\n")
            self.chat_loop()
            
        except ValueError:
            print(f"{Fore.RED}ID tidak valid.")
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")
    
    def delete_conversation(self):
        self.view_conversations()
        
        try:
            conv_id = int(input(f"\n{Fore.GREEN}Masukkan ID percakapan yang akan dihapus: {Style.RESET_ALL}"))
            
            confirm = input(f"{Fore.YELLOW}Yakin ingin menghapus? (y/n): {Style.RESET_ALL}")
            
            if confirm.lower() == 'y':
                self.db.delete_conversation(conv_id)
                print(f"{Fore.GREEN}✓ Percakapan berhasil dihapus.")
            else:
                print(f"{Fore.YELLOW}Dibatalkan.")
                
        except ValueError:
            print(f"{Fore.RED}ID tidak valid.")
        except Exception as e:
            print(f"{Fore.RED}Error: {str(e)}")
    
    def run(self):
        print(f"{Fore.CYAN}{'='*50}")
        print(f"{Fore.CYAN}SELAMAT DATANG DI CHATBOT GEMINI AI")
        print(f"{Fore.CYAN}{'='*50}")
        
        while True:
            self.print_menu()
            
            choice = input(f"\n{Fore.GREEN}Pilih menu (1-5): {Style.RESET_ALL}")
            
            if choice == '1':
                self.start_new_conversation()
            elif choice == '2':
                self.view_conversations()
            elif choice == '3':
                self.continue_conversation()
            elif choice == '4':
                self.delete_conversation()
            elif choice == '5':
                print(f"\n{Fore.CYAN}Terima kasih! Sampai jumpa.")
                break
            else:
                print(f"{Fore.RED}Pilihan tidak valid. Silakan pilih 1-5.")

if __name__ == '__main__':
    app = ChatbotApp()
    app.run()
