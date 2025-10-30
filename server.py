# server.py
import socket
import threading

class BroadcastServer:
    def __init__(self, host='localhost', port=12345):
        self.host = host
        self.port = port
        self.clients = []  # List to store client connections
        self.server_socket = None
        self.lock = threading.Lock()  # Thread lock for safe client list operations
    
    def start_server(self):
        """Start the broadcast server"""
        # Create TCP socket
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        # Bind to host and port
        self.server_socket.bind((self.host, self.port))
        self.server_socket.listen(5)  # Allow up to 5 pending connections
        
        print(f"🚀 Broadcast Server started on {self.host}:{self.port}")
        print("Waiting for clients to connect...")
        
        # Start thread to handle server commands
        command_thread = threading.Thread(target=self.handle_server_commands)
        command_thread.daemon = True
        command_thread.start()
        
        # Accept client connections
        while True:
            try:
                client_socket, client_address = self.server_socket.accept()
                print(f"✅ New client connected: {client_address}")
                
                # Add client to list
                with self.lock:
                    self.clients.append(client_socket)
                
                # Start thread for this client
                client_thread = threading.Thread(
                    target=self.handle_client,
                    args=(client_socket, client_address)
                )
                client_thread.daemon = True
                client_thread.start()
                
            except Exception as e:
                print(f"❌ Error accepting client: {e}")
                break
    
    def handle_client(self, client_socket, client_address):
        """Handle individual client connection"""
        try:
            # Send welcome message
            welcome_msg = "Welcome to Broadcast Server! You are now connected.\n"
            client_socket.send(welcome_msg.encode())
            
            # Keep connection alive and listen for any client messages
            while True:
                data = client_socket.recv(1024).decode()
                if not data:
                    break
                # You can process client messages here if needed
                
        except Exception as e:
            print(f"❌ Client {client_address} disconnected: {e}")
        finally:
            # Remove client from list
            with self.lock:
                if client_socket in self.clients:
                    self.clients.remove(client_socket)
            client_socket.close()
            print(f"🔌 Client {client_address} disconnected")
    
    def broadcast_message(self, message):
        """Send message to all connected clients"""
        if not message:
            return
        
        # Add newline if not present
        if not message.endswith('\n'):
            message += '\n'
        
        disconnected_clients = []
        
        with self.lock:
            for client in self.clients:
                try:
                    client.send(message.encode())
                except:
                    disconnected_clients.append(client)
            
            # Remove disconnected clients
            for client in disconnected_clients:
                self.clients.remove(client)
                client.close()
    
    def handle_server_commands(self):
        """Handle server input for broadcasting messages"""
        print("\n💬 You can now type messages to broadcast to all clients!")
        print("Type 'quit' to stop the server\n")
        
        while True:
            try:
                message = input()
                if message.lower() == 'quit':
                    print("🛑 Shutting down server...")
                    self.shutdown()
                    break
                else:
                    self.broadcast_message(f"📢 SERVER: {message}")
                    print(f"✅ Message broadcasted to {len(self.clients)} clients")
            except Exception as e:
                print(f"❌ Error in command handler: {e}")
                break
    
    def shutdown(self):
        """Shutdown the server gracefully"""
        print("🔔 Notifying all clients about server shutdown...")
        self.broadcast_message("🚨 Server is shutting down. Goodbye!")
        
        with self.lock:
            for client in self.clients:
                client.close()
            self.clients.clear()
        
        if self.server_socket:
            self.server_socket.close()
        
        print("✅ Server shutdown complete")

if __name__ == "__main__":
    server = BroadcastServer()
    try:
        server.start_server()
    except KeyboardInterrupt:
        server.shutdown()
    except Exception as e:
        print(f"❌ Server error: {e}")