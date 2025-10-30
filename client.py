# client.py
import socket
import threading
import time

class BroadcastClient:
    def __init__(self, host='localhost', port=12345):
        self.host = host
        self.port = port
        self.client_socket = None
        self.running = False
    
    def connect_to_server(self):
        """Connect to the broadcast server"""
        try:
            self.client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.client_socket.connect((self.host, self.port))
            self.running = True
            
            print(f"✅ Connected to server at {self.host}:{self.port}")
            print("📡 Listening for broadcast messages...\n")
            
            return True
            
        except Exception as e:
            print(f"❌ Failed to connect to server: {e}")
            return False
    
    def receive_messages(self):
        """Continuously receive messages from server"""
        while self.running:
            try:
                message = self.client_socket.recv(1024).decode()
                if not message:
                    print("🔌 Connection closed by server")
                    break
                print(f"{message}", end='')  # Messages already have newlines
                
            except ConnectionResetError:
                print("🔌 Connection lost with server")
                break
            except Exception as e:
                if self.running:  # Only print error if we're supposed to be running
                    print(f"❌ Error receiving message: {e}")
                break
    
    def start_client(self):
        """Start the client and begin listening for messages"""
        if not self.connect_to_server():
            return
        
        # Start receiving messages in a loop
        try:
            self.receive_messages()
        except KeyboardInterrupt:
            print("\n🛑 Client stopped by user")
        except Exception as e:
            print(f"❌ Client error: {e}")
        finally:
            self.disconnect()
    
    def disconnect(self):
        """Disconnect from server"""
        self.running = False
        if self.client_socket:
            self.client_socket.close()
        print("✅ Disconnected from server")

if __name__ == "__main__":
    client = BroadcastClient()
    client.start_client()