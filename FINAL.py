import socket
import threading
import datetime

# HOST = "127.0.0.1"  
HOST = "0.0.0.0"
PORT = 2222       
LOG_FILE = "honeypot_log.txt"

def log_attempt(ip, data):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] IP: {ip} | Data: {data}\n"
    print(log_entry)
    with open(LOG_FILE, "a") as f:
        f.write(log_entry)

def handle_connection(client_socket, client_address):
    ip = client_address[0]
    try:
        client_socket.send(b"Fake SSH Server: Please enter credentials:\n")
        data = client_socket.recv(1024).decode("utf-8").strip()
        log_attempt(ip, data)
    except Exception as e:
        print(f"Error: {e}")
    client_socket.close()

def start_honeypot():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen(5)
    print(f"Honeypot running on {HOST}:{PORT}...")
    while True:
        client_socket, client_address = server.accept()
        print(f"Connection attempt from {client_address[0]}")
        client_handler = threading.Thread(target=handle_connection, args=(client_socket, client_address))
        client_handler.start()

if __name__ == "__main__":
    start_honeypot()
