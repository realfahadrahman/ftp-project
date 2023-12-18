# Fahad Abdul Rahman #40157997
# Farah Salhany #40074803
# We are the sole authors of this file
# This is the client side of the File Transfer Service

import socket
import sys
import os

CLIENT_DIRECTORY = "clientside"

# Client TCP commands handling
def send_tcp_request(client_socket, server_ip, port, command, is_debug):
    client_socket.connect((server_ip, port))
    client_socket.sendall((command + "\n").encode())
    debug_mode(f"Request sent: {command}", is_debug)

    # get & summary request
    if command.startswith('get') or command.startswith('summary'):
        file_name = command.split()[1]
        full_path = os.path.join(CLIENT_DIRECTORY, file_name)
        with open(full_path, 'wb') as file:
            while True:
                debug_mode(f"Receiving {file_name}...", is_debug)
                data = client_socket.recv(1024)
                if not data:
                    break
                file.write(data)
                file.flush()
        debug_mode(f"File '{file_name}' has been received.", is_debug)

    # put request
    elif command.startswith('put'):
        file_name = command.split()[1]
        full_path = os.path.join(CLIENT_DIRECTORY, file_name)
        if os.path.exists(full_path) and os.path.isfile(full_path):
            print(f"File '{file_name}' found, size: {os.path.getsize(full_path)} bytes")
            with open(full_path, 'rb') as file:
                debug_mode(f"Uploading '{file_name}'...", is_debug)
                total_sent = 0
                while True:
                    data = file.read(1024)
                    if not data:
                        break
                    client_socket.send(data)
                    total_sent += len(data)
                    debug_mode(f"Sent {len(data)} bytes, total sent: {total_sent} bytes", is_debug)
            client_socket.shutdown(socket.SHUT_WR)
            debug_mode(f"File '{file_name}' has been sent. Total bytes sent: {total_sent}", is_debug)
        else:
            debug_mode(f"File not found.", is_debug)
        
    # change name request
    elif command.startswith('change'):
        client_socket.sendall(command.encode())
        response = client_socket.recv(1024)
        debug_mode(f"Server Response: {response}", is_debug)

    else:
        response = client_socket.recv(1024)
        debug_mode(f"Server Response: {response}", is_debug)

# Client UDP commands handling
def send_udp_request(client_socket, server_ip, port, command, is_debug):
    client_socket.sendto(command.encode(), (server_ip, port))
    debug_mode(f"Request sent: {command}", is_debug)

    # get & summary request
    if command.startswith('get') or command.startswith('summary'):
        file_name = command.split()[1]
        full_path = os.path.join(CLIENT_DIRECTORY, file_name)
        with open(full_path, 'wb') as file:
            while True:
                debug_mode(f"Receiving {file_name}...", is_debug)
                data, _ = client_socket.recvfrom(1024)
                if data == b'EOF':
                    break
                debug_mode(f"Received chunk of size: {len(data)} bytes", is_debug)
                file.write(data)
        debug_mode(f"File '{file_name}' has been received.", is_debug)

    # put request
    elif command.startswith('put'):
        file_name = command.split()[1]
        full_path = os.path.join(CLIENT_DIRECTORY, file_name)
        client_socket.sendto(command.encode(), (server_ip, port))
        if os.path.exists(full_path) and os.path.isfile(full_path):
            debug_mode(f"File '{file_name}' found, size: {os.path.getsize(full_path)} bytes", is_debug)
            with open(full_path, 'rb') as file:
                while True:
                    data = file.read(1024)
                    if not data:
                        break
                    client_socket.sendto(data, (server_ip, port))
            client_socket.sendto(b'EOF', (server_ip, port))
            debug_mode(f"File '{file_name}' has been sent.", is_debug)
        else:
            debug_mode(f"File not found.", is_debug)

    # change name request
    elif command.startswith('change'):
        response, _ = client_socket.recvfrom(1024)
        debug_mode(f"Server Response: {response.decode()}", is_debug)
        
    else:
        response, _ = client_socket.recvfrom(1024)
        debug_mode(f"Server Response: {response}", is_debug)

# Prints debug messages if debug mode is on.
def debug_mode(message, is_debug):
    if is_debug:
        print(message)

def main():
    if len(sys.argv) != 4:
        print("Usage: python client.py <SERVER_IP> <PORT> <DEBUG_MODE>")
        sys.exit(1)

    server_ip = sys.argv[1]
    port = int(sys.argv[2])
    debug_flag = int(sys.argv[3])
    is_debug = debug_flag == 1

    while True:
        protocol_input = input("Enter 1 for TCP or 2 for UDP: ")
        if protocol_input not in ['1', '2']:
            print("Invalid input. Please enter 1 for TCP or 2 for UDP.")
            continue

        command = input("Enter a command: ").strip()
        if command.lower() == 'bye':
            break

        # Handling TCP requests
        if protocol_input == '1':
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client_socket:
                send_tcp_request(client_socket, server_ip, port, command, is_debug)

        # Handling UDP requests
        elif protocol_input == '2':
            with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client_socket:
                send_udp_request(client_socket, server_ip, port, command, is_debug)

if __name__ == "__main__":
    main()