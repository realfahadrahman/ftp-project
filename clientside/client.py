# Fahad Abdul Rahman #40157997
# Farah Salhany #40074803
# We are the sole authors of this file
# This is the client side of the ftp software using TCP

import socket
import os

client_directory = "clientside"

def send_tcp_request(server_ip, server_port, request):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect((server_ip, server_port))
        s.sendall((request + "\n").encode())

        # get & summary request
        if request.startswith('get') or request.startswith('summary'):
            file_name = request.split()[1]
            full_path = os.path.join(client_directory, file_name)
            with open(full_path, 'wb') as file:
                while True:
                    print(f"Receiving {file_name}...")
                    data = s.recv(1024)
                    if not data:
                        break
                    file.write(data)
                    file.flush()
            print(f"File '{file_name}' has been received.")

        # put request
        elif request.startswith('put'):
            file_name = request.split()[1]
            full_path = os.path.join(client_directory, file_name)
            if os.path.exists(full_path) and os.path.isfile(full_path):
                print(f"File '{file_name}' found, size: {os.path.getsize(full_path)} bytes")
                with open(full_path, 'rb') as file:
                    print(f"Uploading '{file_name}'...")
                    while True:
                        data = file.read(1024)
                        if not data:
                            break
                        s.send(data)
                s.shutdown(socket.SHUT_WR)
            else:
                print(f'File not found')
            print(f"File '{file_name}' has beebeen sent.")

        # change name request
        elif request.startswith('change'):
            s.sendall(request.encode())
            response = s.recv(1024)
            print("Server Response:", response.decode())

        else:
            response = s.recv(1024)
            print("Server Response:", response.decode())


def send_udp_request(server_ip, server_port, request):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.sendto(request.encode(), (server_ip, server_port))

        # get & summary request
        if request.startswith('get') or request.startswith('summary'):
            file_name = request.split()[1]
            with open(file_name, 'wb') as file:
                while True:
                    data, _ = s.recvfrom(1024)
                    if data == b'EOF':
                        break
                    file.write(data)
            print(f"File '{file_name}' has been received.")

        # put request
        elif request.startswith('put'):
            file_name = request.split()[1]
            full_path = os.path.join(client_directory, file_name)

            if os.path.exists(full_path) and os.path.isfile(full_path):
                s.sendto(request.encode(), (server_ip, server_port))
                print(f"File '{file_name}' found, size: {os.path.getsize(full_path)} bytes")
                with open(full_path, 'rb') as file:
                    while True:
                        data = file.read(1024)
                        if not data:
                            break
                        s.sendto(data, (server_ip, server_port))
                s.sendto(b'EOF', (server_ip, server_port))
            else:
                print(f'File not found')

        else:
            response, _ = s.recvfrom(1024)
            print("Response:", response.decode())


def main():
    server_ip = '0.0.0.0'
    server_port = 2020

    while True:
        protocol_input = input("Enter 1 for TCP or 2 for UDP: ")
        if protocol_input not in ['1', '2']:
            print("Invalid input. Please enter 1 for TCP or 2 for UDP.")
            continue

        command = input("Enter a command: ")
        if command.lower() == 'bye':
            break

        if protocol_input == '1':
            send_tcp_request(server_ip, server_port, command)
        elif protocol_input == '2':
            send_udp_request(server_ip, server_port, command)

if __name__ == "__main__":
    main()
