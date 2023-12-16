# Fahad Abdul Rahman #40157997
# Farah Salhany #40074803
# We are the sole authors of this file
# This is the server side of the ftp software using TCP

import socket
import threading
import os
import tempfile

server_directory = "serverside"

def handle_tcp_request(client_socket):
    try:
        while True:
            data = client_socket.recv(1024).decode()
            commands = data.split('\n')
            for command in commands:
                command = command.strip()
                if not command:
                    continue
      
                args = command.split()
                cmd = args[0].lower()
        
                # get command
                if cmd == 'get':
                    print(f"Request received: {command}")
                    file_name = os.path.join(server_directory, args[1])
                    if os.path.exists(file_name) and os.path.isfile(file_name):
                        print(f"File '{args[1]}' found, size: {os.path.getsize(file_name)} bytes")
                        with open(file_name, 'rb') as f:
                            print(f"Sending '{args[1]}'...")
                            while True:
                                data = f.read(1024)
                                if not data:
                                    break
                                client_socket.send(data)
                        client_socket.shutdown(socket.SHUT_WR)
                    else:
                        client_socket.send(b'File not found')
                    print(f"File '{args[1]}' has been sent.")

                # put command
                elif cmd == 'put':
                    file_name = args[1]
                    full_path = os.path.join(server_directory, file_name)
                    print(f"Request received: put {file_name}")
                    with open(full_path, 'wb') as f:
                        while True:
                            print(f"Receiving {file_name}...")
                            data = client_socket.recv(1024)
                            if not data:
                                break
                            f.write(data)
                    print(f"File '{file_name}' has been received.")

                # change file name command
                elif cmd == 'change' and len(args) == 3:
                    old_file_name = os.path.join(server_directory, args[1])
                    new_file_name = os.path.join(server_directory, args[2])
                    print(f"Request received: change {args[1]} {args[2]}")

                    if os.path.exists(old_file_name):
                        os.rename(old_file_name, new_file_name)
                        response = f"File renamed from {args[1]} to {args[2]}"
                    else:
                        response = "File not found"
                    client_socket.send(response.encode())

                # help command
                elif cmd == 'help':
                    print(f"Request received: help")
                    print(f"Help on the way...")
                    help_msg = "Available commands: get, put, change, summary, help, bye"
                    client_socket.send(help_msg.encode())

                # summary command
                elif cmd == 'summary':
                    file_name = os.path.join(server_directory, args[1])
                    print(f"Request received: summary {args[1]}")
                    summary = calculate_summary(file_name)
                    if summary:
                        max_val, min_val, avg_val = summary
                        summary_msg = f"Max: {max_val}, Min: {min_val}, Average: {avg_val:.2f}"
                        client_socket.send(summary_msg.encode())
                    else:
                        client_socket.send(b"Error occurred")

                # bye command
                elif cmd == 'bye':
                    print(f"Request received: bye")
                    break
                else:
                    client_socket.send(b"Unknown command")

    except Exception as e:
        print(f"Error occurred: {e}")
    finally:
        client_socket.close()

def handle_udp_request(request, client_address, server_socket):
    args = request.split()
    cmd = args[0].lower()

    # get command
    if cmd == 'get':
        file_name = args[1]
        if os.path.exists(file_name) and os.path.isfile(file_name):
            with open(file_name, 'rb') as f:
                data = f.read(1024)
                while data:
                    server_socket.sendto(data, client_address)
                    data = f.read(1024)
            server_socket.sendto(b'EOF', client_address)
        else:
            server_socket.sendto(b'File not found', client_address)

    # put command
    elif cmd == 'put':
        file_name = args[1]
        full_path = os.path.join(server_directory, file_name)
        with open(full_path, 'wb') as f:
            while True:
                data, _ = server_socket.recvfrom(1024)
                if data == b'EOF':
                    break
                f.write(data)

    # change file name command
    elif cmd == 'change':
        old_file = args[1]
        new_file = args[2]
        if os.path.exists(old_file):
            os.rename(old_file, new_file)
            server_socket.sendto(f"File renamed to {new_file}".encode(), client_address)
        else:
            server_socket.sendto(b"File not found", client_address)
    
    # help command
    elif cmd == 'help':
        help_msg = "Available commands: get, put, change, summary, help, bye"
        server_socket.sendto(help_msg.encode(), client_address)

    # summary command
    elif cmd == 'summary':
        file_name = args[1]
        summary = calculate_summary(file_name)
        if summary:
            summary_file_path = create_summary_file(summary, file_name)
            with open(summary_file_path, 'rb') as file:
                data = file.read(1024)
                while data:
                    server_socket.sendto(data, client_address)
                    data = file.read(1024)
            server_socket.sendto(b'EOF', client_address)
            os.remove(summary_file_path)
        else:
            server_socket.sendto(b"Error occurred", client_address)

    # bye command
    elif cmd == 'bye':
        bye_msg = "Goodbye!"
        server_socket.sendto(bye_msg.encode(), client_address)

    else:
        client_socket.send(b"Unknown command")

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


def run_tcp_server(server_ip, server_port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((server_ip, server_port))
        server_socket.listen(5)
        print(f"TCP Server listening")

        while True:
            client_socket, client_address = server_socket.accept()
            print(f"Accepted TCP connection from {client_address}")
            threading.Thread(target=handle_tcp_request, args=(client_socket,)).start()


def run_udp_server(server_ip, server_port):
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server_socket:
        server_socket.bind((server_ip, server_port))
        print(f"UDP Server listening")

        while True:
            request, client_address = server_socket.recvfrom(1024)
            handle_udp_request(request.decode('utf-8'), client_address, server_socket)


def main():
    server_ip = '0.0.0.0'
    server_port = 2020

    # Running TCP and UDP servers on different threads
    tcp_thread = threading.Thread(target=run_tcp_server, args=(server_ip, server_port))
    udp_thread = threading.Thread(target=run_udp_server, args=(server_ip, server_port))

    tcp_thread.start()
    udp_thread.start()

    tcp_thread.join()
    udp_thread.join()        

if __name__ == "__main__":
    main()