import socket
import threading
import datetime
import tkinter as tk
from tkinter import messagebox
import os
import platform
import requests


HOST = "0.0.0.0"
PORT = 2222
LOG_FILE = "honeypot_log.txt"
BANNER = "Fake SSH Server: Please enter your username and password.\n"

stop_event = threading.Event()
server_thread = None


def log_attempt(ip, data, location="Unknown"):
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    log_entry = f"[{timestamp}] IP: {ip} | Location: {location} | Data: {data}\n"
    print(log_entry)
    with open(LOG_FILE, "a") as f:
        f.write(log_entry)


def get_geolocation(ip):
    try:
        response = requests.get(f"https://ipinfo.io/{ip}/json", timeout=3)
        info = response.json()
        return f"{info.get('city', 'Unknown')}, {info.get('country', 'Unknown')}"
    except:
        return "Unknown"


def handle_connection(client_socket, client_address):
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


def honeypot_server():
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)

    try:
        server.bind((HOST, PORT))
        server.listen(50)
        print(f"\n[+] Honeypot running on {HOST}:{PORT}")
        print("[+] Waiting for connection attempts... (Click Stop to shut down)\n")

        while not stop_event.is_set():
            server.settimeout(1.0)
            try:
                client_socket, client_address = server.accept()
                print(f"[⚠️ ] Connection attempt from {client_address[0]}")
                thread = threading.Thread(target=handle_connection, args=(client_socket, client_address))
                thread.start()
            except socket.timeout:
                continue

    except Exception as e:
        print(f"[!] Server error: {e}")
    finally:
        server.close()
        print("[*] Honeypot server stopped.\n")


def start_honeypot():
    global server_thread
    if server_thread and server_thread.is_alive():
        messagebox.showinfo("Already Running", "The honeypot is already running.")
        return

    if PORT < 1024 and platform.system() == "Windows":
        messagebox.showerror("Permission Denied", "Use a port above 1024 on Windows.")
        return

    stop_event.clear()
    server_thread = threading.Thread(target=honeypot_server, daemon=True)
    server_thread.start()
    messagebox.showinfo("Started", f"Honeypot started on port {PORT}.")

def stop_honeypot():
    if not server_thread or not server_thread.is_alive():
        messagebox.showinfo("Not Running", "The honeypot is not running.")
        return

    stop_event.set()
    server_thread.join()
    messagebox.showinfo("Stopped", "Honeypot has been stopped.")


def create_gui():
    root = tk.Tk()
    root.title("SSH Honeypot Control")
    root.geometry("300x200")

    title = tk.Label(root, text="🛡️ SSH Honeypot Control Panel", font=("Arial", 14))
    title.pack(pady=10)

    start_btn = tk.Button(root, text="▶ Start Honeypot", width=20, command=start_honeypot)
    start_btn.pack(pady=5)

    stop_btn = tk.Button(root, text="■ Stop Honeypot", width=20, command=stop_honeypot)
    stop_btn.pack(pady=5)

    exit_btn = tk.Button(root, text="⏹ Exit", width=20, command=lambda: (stop_honeypot(), root.destroy()))
    exit_btn.pack(pady=20)

    root.mainloop()

if __name__ == "__main__":
    create_gui()