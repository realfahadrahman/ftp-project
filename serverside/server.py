# Fahad Abdul Rahman #40157997
# Farah Salhany #40074803
# We are the sole authors of this file
# This is the server side of the ftp software using TCP

import socket
import threading
import os
import sys

# Server configuration
SERVER_HOST = '0.0.0.0'
BUFFER_SIZE = 1024
SERVER_DIRECTORY = "server_files"

def debug_mode(message, is_debug):
    """
    Prints debug messages if debug mode is on.
    """
    if is_debug:
        print(message)

def handle_request(client_socket, is_debug, protocol):
    """
    Handles incoming requests and performs the corresponding actions.
    """
    request = client_socket.recv(BUFFER_SIZE).decode().strip()
    debug_mode(f"Received request: {request}", is_debug)

    request_parts = request.split()
    command = request_parts[0]

    if command == 'put':
        handle_put(client_socket, request_parts[1], is_debug)

    elif command == 'get':
        handle_get(client_socket, request_parts[1], is_debug)

    elif command == 'change':
        handle_change(client_socket, request_parts[1], request_parts[2], is_debug)

    elif command == 'help':
        client_socket.send('Supported commands: put, get, change, help, bye'.encode())
        print("help sent")

    elif command == 'bye':
        client_socket.send('Goodbye!'.encode())
        client_socket.close()
        return False

    else:
        client_socket.send('Invalid command'.encode())

    return True

def handle_put(client_socket, filename, is_debug):
    file_path = os.path.join(SERVER_DIRECTORY, filename)
    os.makedirs(os.path.dirname(file_path), exist_ok=True)

    with open(file_path, 'wb') as file:
        while True:
            data = client_socket.recv(BUFFER_SIZE)
            if not data:
                break
            file.write(data)

    client_socket.send('File uploaded successfully'.encode())
    debug_mode(f"File {filename} saved", is_debug)

def handle_get(client_socket, filename, is_debug):
    file_path = os.path.join(SERVER_DIRECTORY, filename)

    if os.path.exists(file_path):
        client_socket.send(f'OK {os.path.getsize(file_path)}'.encode())
        with open(file_path, 'rb') as file:
            while (data := file.read(BUFFER_SIZE)):
                client_socket.send(data)
    else:
        client_socket.send('ERROR'.encode())

    debug_mode(f"File {filename} sent", is_debug)

def handle_change(client_socket, old_filename, new_filename, is_debug):
    old_file_path = os.path.join(SERVER_DIRECTORY, old_filename)
    new_file_path = os.path.join(SERVER_DIRECTORY, new_filename)

    if os.path.exists(old_file_path):
        os.rename(old_file_path, new_file_path)
        client_socket.send('File name changed'.encode())
        debug_mode(f"File renamed from {old_filename} to {new_filename}", is_debug)
    else:
        client_socket.send('ERROR'.encode())

def run_tcp_server(port, is_debug):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((SERVER_HOST, port))
        server_socket.listen()
        debug_mode("TCP Server listening", is_debug)

        while True:
            client_socket, client_address = server_socket.accept()
            debug_mode(f"Accepted TCP connection from {client_address}", is_debug)
            threading.Thread(target=handle_tcp_connection, args=(client_socket, is_debug)).start()

def handle_tcp_connection(client_socket, is_debug):
    while handle_request(client_socket, is_debug, "TCP"):
        pass

def run_udp_server(port, is_debug):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server_socket:
        server_socket.bind((SERVER_HOST, port))
        debug_mode("UDP Server listening", is_debug)

        while True:
            data, client_address = server_socket.recvfrom(BUFFER_SIZE)
            threading.Thread(target=handle_udp_request, args=(server_socket, data, client_address, is_debug)).start()

def handle_udp_request(server_socket, data, client_address, is_debug):
    request = data.decode().strip()
    debug_mode(f"Received UDP request: {request}", is_debug)
    # Handle UDP request (Similar to TCP, but with UDP-specific logic)

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python server.py <PORT> <DEBUG_MODE>")
        sys.exit(1)

    port = int(sys.argv[1])
    debug_flag = int(sys.argv[2])
    is_debug = debug_flag == 1

    os.makedirs(SERVER_DIRECTORY, exist_ok=True)

    # Running TCP and UDP servers on different threads
    threading.Thread(target=run_tcp_server, args=(port, is_debug)).start()
    threading.Thread(target=run_udp_server, args=(port, is_debug)).start()
