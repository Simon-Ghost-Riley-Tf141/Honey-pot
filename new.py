import socket
import threading
import datetime
import os
import platform
import requests

HOST = "0.0.0.0"        
PORT = 2222              
LOG_FILE = "honeypot_log.txt"
BANNER = "Fake SSH Server: Please enter your username and password.\n"

def log_attempt(ip, data, location="Unknown"):
    """Logs the IP, credentials, and geolocation to file and console."""
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] IP: {ip} | Location: {location} | Data: {data}\n"
    print(log_entry)
    with open(LOG_FILE, "a") as f:
        f.write(log_entry)

def get_geolocation(ip):
    """Returns city and country of IP using ipinfo.io."""
    try:
        response = requests.get(f"https://ipinfo.io/{ip}/json", timeout=3)
        info = response.json()
        return f"{info.get('city', 'Unknown')}, {info.get('country', 'Unknown')}"
    except:
        return "Unknown"

def handle_connection(client_socket, client_address):
    """Handles interaction with a connecting client."""
    ip = client_address[0]
    location = get_geolocation(ip)

    try:
        client_socket.send(BANNER.encode())

        client_socket.send(b"Username: ")
        username = client_socket.recv(1024).decode("utf-8").strip()

        client_socket.send(b"Password: ")
        password = client_socket.recv(1024).decode("utf-8").strip()

        data = f"{username}:{password}"
        log_attempt(ip, data, location)

        client_socket.send(b"Access denied. Connection will be terminated.\n")

    except Exception as e:
        print(f"[!] Error with {ip}: {e}")
    finally:
        client_socket.close()

def check_port_permission():
    """Checks if binding to PORT is allowed based on OS/platform."""
    if PORT < 1024:
        if platform.system() == "Windows":
            print("[!] Ports below 1024 require admin privileges on Windows. Use a port like 2222 or run as Administrator.")
            return False
        else:
            try:
                return os.geteuid() == 0
            except AttributeError:
                print("[!] Cannot verify root privileges. Assuming non-root. Use port 1024+ or run as root.")
                return False
    return True

def start_honeypot():
    """Starts the honeypot server."""
    if not check_port_permission():
        return

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server.bind((HOST, PORT))
        server.listen(50)

        print(f"[+] Honeypot running on {HOST}:{PORT}")
        print("[+] Waiting for connection attempts...\n")

        while True:
            client_socket, client_address = server.accept()
            print(f"[⚠️ ] Connection attempt from {client_address[0]}")
            thread = threading.Thread(target=handle_connection, args=(client_socket, client_address))
            thread.start()
    except PermissionError:
        print(f"[!] Permission denied. Try using a port above 1024 or run as Administrator/root.")
    except Exception as e:
        print(f"[!] Server error: {e}")
    finally:
        server.close()

if __name__ == "__main__":
    start_honeypot()