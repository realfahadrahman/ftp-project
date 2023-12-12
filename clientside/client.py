# Fahad Abdul Rahman #40157997
# Farah Salhany #40074803
# We are the sole authors of this file
# This is the client side of the ftp software using TCP

import socket
import sys
import os

BUFFER_SIZE = 1024

def send_file_data(client_socket, file_path):
    with open(file_path, 'rb') as file:
        while True:
            data = file.read(BUFFER_SIZE)
            if not data:
                break
            client_socket.send(data)

def receive_file_data(client_socket, file_path, file_size):
    with open(file_path, 'wb') as file:
        remaining = file_size
        while remaining:
            data = client_socket.recv(min(BUFFER_SIZE, remaining))
            if not data:
                break
            file.write(data)
            remaining -= len(data)

def main():
    if len(sys.argv) != 3:
        print("Usage: python client.py <SERVER_IP> <PORT>")
        sys.exit(1)

    server_ip = sys.argv[1]
    port = int(sys.argv[2])
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    client_socket.connect((server_ip, port))

    while True:
        command = input("Enter command: ").strip()
        if command:
            client_socket.send(command.encode())
            cmd, *args = command.split()

            if cmd == 'put' and len(args) == 1:
                if os.path.exists(args[0]):
                    file_size = os.path.getsize(args[0])
                    client_socket.send(str(file_size).encode())
                    send_file_data(client_socket, args[0])
                else:
                    print("File not found.")
            
            elif cmd == 'get' and len(args) == 1:
                response = client_socket.recv(BUFFER_SIZE).decode()
                if response.startswith('OK'):
                    _, file_size = response.split()
                    client_socket.send(b'ACK')  # Send acknowledgment
                    receive_file_data(client_socket, args[0], int(file_size))
                else:
                    print(response)
            
            elif cmd == 'bye':
                break
            
            else:
                response = client_socket.recv(BUFFER_SIZE).decode()
                print(response)

    client_socket.close()

if __name__ == "__main__":
    main()
