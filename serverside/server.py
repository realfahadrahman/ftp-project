# Fahad Abdul Rahman #40157997
# Farah Salhany #40074803
# We are the sole authors of this file
# This is the server side of the ftp software using TCP

import socket
import threading
import os
import sys

SERVER_HOST = '0.0.0.0'
BUFFER_SIZE = 1024
SERVER_DIRECTORY = "server_files"

def handle_client_connection(client_socket):
    while True:
        request = client_socket.recv(BUFFER_SIZE).decode().strip()
        if not request:
            break

        command, *args = request.split()
        if command == 'put':
            handle_put(client_socket, *args)
        elif command == 'get':
            handle_get(client_socket, *args)
        elif command == 'change':
            handle_change(client_socket, *args)
        elif command == 'bye':
            client_socket.send('Goodbye!'.encode())
            break
        else:
            client_socket.send('Invalid command'.encode())

    client_socket.close()

def handle_put(client_socket, filename, file_size):
    file_path = os.path.join(SERVER_DIRECTORY, filename)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    with open(file_path, 'wb') as file:
        remaining = int(file_size)
        while remaining:
            data = client_socket.recv(min(BUFFER_SIZE, remaining))
            if not data:
                break
            file.write(data)
            remaining -= len(data)

    client_socket.send('File uploaded successfully'.encode())

def handle_get(client_socket, filename):
    file_path = os.path.join(SERVER_DIRECTORY, filename)

    if os.path.exists(file_path):
        client_socket.send(f'OK {os.path.getsize(file_path)}'.encode())
        client_socket.recv(BUFFER_SIZE)  # Wait for client confirmation
        with open(file_path, 'rb') as file:
            while (data := file.read(BUFFER_SIZE)):
                client_socket.send(data)
    else:
        client_socket.send('ERROR: File not found'.encode())

def handle_change(client_socket, old_filename, new_filename):
    old_file_path = os.path.join(SERVER_DIRECTORY, old_filename)
    new_file_path = os.path.join(SERVER_DIRECTORY, new_filename)

    if os.path.exists(old_file_path):
        os.rename(old_file_path, new_file_path)
        client_socket.send('File name changed successfully'.encode())
    else:
        client_socket.send('ERROR: File not found'.encode())

def run_server(port):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.bind((SERVER_HOST, port))
    server_socket.listen()

    print(f"Server listening on port {port}")
    while True:
        client_socket, addr = server_socket.accept()
        print(f"Accepted connection from {addr}")
        threading.Thread(target=handle_client_connection, args=(client_socket,)).start()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python server.py <PORT>")
        sys.exit(1)

    port = int(sys.argv[1])
    os.makedirs(SERVER_DIRECTORY, exist_ok=True)
    run_server(port)
