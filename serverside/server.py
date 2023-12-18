# Fahad Abdul Rahman #40157997
# Farah Salhany #40074803
# We are the sole authors of this file
# This is the server side of the File Transfer Service

import socket
import threading
import os
import sys
import tempfile

# Server configuration
SERVER_DIRECTORY = "serverside"
BUFFER_SIZE = 1024
SERVER_IP = '0.0.0.0'

is_receiving_file = False
expected_file_name = ""

# Server TCP commands handling
def handle_tcp_request(client_socket, is_debug):
    try:
        while True:
            command_data = client_socket.recv(BUFFER_SIZE)
            if not command_data:
                break

            command = command_data.decode().split('\n')[0]
            args = command.strip().split()
            cmd = args[0].lower()
    
            # get request
            if cmd == 'get':
                debug_mode(f"Request received: {command}", is_debug)
                file_name = os.path.join(SERVER_DIRECTORY, args[1])
                if os.path.exists(file_name) and os.path.isfile(file_name):
                    print(f"File '{args[1]}' found, size: {os.path.getsize(file_name)} bytes")
                    with open(file_name, 'rb') as f:
                        debug_mode(f"Sending '{args[1]}'...", is_debug)
                        while True:
                            data = f.read(1024)
                            if not data:
                                break
                            client_socket.send(data)
                    client_socket.shutdown(socket.SHUT_WR)
                    debug_mode(f"File '{args[1]}' has been sent.", is_debug)
                else:
                    client_socket.send(b'File not found')

            # put command
            elif cmd == 'put':
                debug_mode(f"Request received: {command}", is_debug)
                file_name = args[1]
                full_path = os.path.join(SERVER_DIRECTORY, file_name)
                total_received = 0
                with open(full_path, 'wb') as f:
                    total_received = 0
                    debug_mode(f"Receiving {file_name}...", is_debug)
                    while True:
                        data = client_socket.recv(1024)
                        if not data:
                            break
                        f.write(data)
                        total_received += len(data)
                        debug_mode(f"Received {len(data)} bytes, total received: {total_received} bytes", is_debug)
                debug_mode(f"File '{file_name}' has been received. Total bytes received: {total_received}", is_debug)

            # change file name command
            elif cmd == 'change' and len(args) == 3:
                debug_mode(f"Request received: {command}", is_debug)
                old_file_name = os.path.join(SERVER_DIRECTORY, args[1])
                new_file_name = os.path.join(SERVER_DIRECTORY, args[2])

                if os.path.exists(old_file_name):
                    os.rename(old_file_name, new_file_name)
                    response = f"File renamed from {args[1]} to {args[2]}"
                else:
                    response = f"File not found"
                client_socket.send(response.encode())

            # help command
            elif cmd == 'help':
                debug_mode(f"Request received: {command}", is_debug)
                debug_mode(f"Help on the way...", is_debug)
                help_msg = "Available commands: get, put, change, summary, help, bye"
                client_socket.send(help_msg.encode())

            # summary command
            elif cmd == 'summary':
                debug_mode(f"Request received: {command}", is_debug)
                file_name = os.path.join(SERVER_DIRECTORY, args[1])
                summary = calculate_summary(file_name)
                if summary:
                    max_val, min_val, avg_val = summary
                    summary_msg = f"Max: {max_val}, Min: {min_val}, Average: {avg_val:.2f}"
                    client_socket.send(summary_msg.encode())
                    client_socket.shutdown(socket.SHUT_WR)
                else:
                    client_socket.send(b"Error occurred")
                debug_mode(f"File '{args[1]}' has been sent.", is_debug)

            # bye command
            elif cmd == 'bye':
                debug_mode(f"Request received: {command}", is_debug)
                break
            else:
                client_socket.send(b"Unknown command")
    except Exception as e:
        print(f"Error occurred: {e}")
    finally:
        client_socket.close()

# Server UDP commands handling
def handle_udp_request(request, client_address, server_socket, is_debug):
    global is_receiving_file, expected_file_name
    if is_receiving_file:
        if request == b'EOF':
            is_receiving_file = False
            debug_mode(f"File '{expected_file_name}' has been received.", is_debug)
        else:
            with open(os.path.join(SERVER_DIRECTORY, expected_file_name), 'ab') as f:
                f.write(request)
        return

    args = request.decode().split()
    cmd = args[0].lower()

    # get command
    if cmd == 'get':
        debug_mode(f"Request received: {request.decode()}", is_debug)
        file_name = os.path.join(SERVER_DIRECTORY, args[1])
        if os.path.exists(file_name) and os.path.isfile(file_name):
            print(f"File '{args[1]}' found, size: {os.path.getsize(file_name)} bytes")
            with open(file_name, 'rb') as f:
                debug_mode(f"Sending '{args[1]}'...", is_debug)
                data = f.read(1024)
                while data:
                    server_socket.sendto(data, client_address)
                    debug_mode(f"Sent chunk of size: {len(data)} bytes", is_debug)
                    data = f.read(1024)
            server_socket.sendto(b'EOF', client_address)
            debug_mode(f"File '{args[1]}' has been sent.", is_debug)
        else:
            server_socket.sendto(b'File not found', client_address)

    # put command
    elif cmd == 'put':
        debug_mode(f"Request received: {request.decode()}", is_debug)
        expected_file_name = args[1]
        is_receiving_file = True

    # change file name command
    elif cmd == 'change':
        debug_mode(f"Request received: {request.decode()}", is_debug)
        old_file_name, new_file_name = args[1], args[2]
        old_file_path = os.path.join(SERVER_DIRECTORY, old_file_name)
        new_file_path = os.path.join(SERVER_DIRECTORY, new_file_name)
        if os.path.exists(old_file_path):
            os.rename(old_file_path, new_file_path)
            server_socket.sendto(f"File renamed to {new_file_name}".encode(), client_address)
        else:
            server_socket.sendto(b"File not found", client_address)
    
    # help command
    elif cmd == 'help':
        debug_mode(f"Request received: {request.decode()}", is_debug)
        help_msg = f"Available commands: get, put, change, summary, help, bye"
        server_socket.sendto(help_msg.encode(), client_address)

    # summary command
    elif cmd == 'summary':
        debug_mode(f"Request received: {request.decode()}", is_debug)
        file_name = args[1]
        file_path = os.path.join(SERVER_DIRECTORY, args[1])
        summary = calculate_summary(file_path)
            
        if summary:
            max_val, min_val, avg_val = summary
            summary_content = f"Max: {max_val}, Min: {min_val}, Average: {avg_val:.2f}"
            temp_dir = tempfile.gettempdir()
            summary_file_path = os.path.join(temp_dir, f"summary_{file_name}")

            with open(summary_file_path, 'w') as summary_file:
                summary_file.write(summary_content)
            
            with open(summary_file_path, 'rb') as f:
                data = f.read(1024)
                while data:
                    server_socket.sendto(data, client_address)
                    data = f.read(1024)
            server_socket.sendto(b'EOF', client_address)
            os.remove(summary_file_path)
        else:
            server_socket.sendto(b"Error occurred", client_address)

    # bye command
    elif cmd == 'bye':
        debug_mode(f"Request received: {request.decode()}", is_debug)
        bye_msg = "Goodbye!"
        server_socket.sendto(bye_msg.encode(), client_address)

    else:
        server_socket.sendto(b"Unknown command")

def calculate_summary(file_name):
    try:
        with open(file_name, 'r') as file:
            print(f"Reading {file_name} file")
            numbers = [float(line.strip()) for line in file if line.strip().isdigit()]
        if not numbers:
            return None
        return max(numbers), min(numbers), sum(numbers) / len(numbers)
    except Exception as e:
        print(f"Error calculating summary: {e}")
    return None

def create_summary_file(summary, file_name):
    max_val, min_val, avg_val = summary
    summary_content = f"Max: {max_val}\nMin: {min_val}\nAverage: {avg_val:.2f}\n"
    temp_dir = tempfile.gettempdir()
    summary_file_path = os.path.join(temp_dir, f"summary_{file_name}")
    with open(summary_file_path, 'w') as summary_file:
        summary_file.write(summary_content)
    return summary_file_path

# runs TCP server
def run_tcp_server(port, is_debug):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((SERVER_IP, port))
        server_socket.listen()
        debug_mode("TCP Server listening", is_debug)

        while True:
            client_socket, client_address = server_socket.accept()
            debug_mode(f"Accepted TCP connection from {client_address}", is_debug)
            threading.Thread(target=handle_tcp_request, args=(client_socket, is_debug)).start()

# runs UDP server
def run_udp_server(port, is_debug):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server_socket:
        server_socket.bind((SERVER_IP, port))
        debug_mode("UDP Server listening", is_debug)

        while True:
            request, client_address = server_socket.recvfrom(BUFFER_SIZE)
            threading.Thread(target=handle_udp_request, args=(request, client_address, server_socket, is_debug)).start()

# Prints debug messages if debug mode is on.
def debug_mode(message, is_debug):
    if is_debug:
        print(message)

def main():
    if len(sys.argv) < 3:
        print("Usage: python server.py <PORT> <DEBUG_MODE>")
        sys.exit(1)

    port = int(sys.argv[1])
    debug_flag = int(sys.argv[2])
    is_debug = debug_flag == 1

    # Running TCP and UDP servers on different threads
    tcp_thread = threading.Thread(target=run_tcp_server, args=(port, is_debug))
    udp_thread = threading.Thread(target=run_udp_server, args=(port, is_debug))

    tcp_thread.start()
    udp_thread.start()

    tcp_thread.join()
    udp_thread.join()        

if __name__ == "__main__":
    main()