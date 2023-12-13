# Fahad Abdul Rahman #40157997
# Farah Salhany #40074803
# We are the sole authors of this file
# This is the client side of the ftp software using TCP

import socket
import sys
import os

def debug_mode(message, is_debug):
    """
    Prints debug messages if debug mode is on.
    """
    if is_debug:
        print(message)

def send_request(sock, server_address, request, is_tcp, is_debug):
    """
    Sends a request to the server and handles the response.
    """
    if is_tcp:
        sock.send(request.encode())
    else:
        sock.sendto(request.encode(), server_address)

    debug_mode(f"Request sent: {request}", is_debug)
    return handle_response(sock, is_tcp, is_debug)

def handle_response(sock, is_tcp, is_debug):
    """
    Receives the response from the server and processes it.
    """
    if is_tcp:
        response = sock.recv(1024).decode()
    else:
        response, _ = sock.recvfrom(1024)

    debug_mode(f"Response received: {response}", is_debug)
    return response

def main():
    if len(sys.argv) != 4:
        print("Usage: python client.py <SERVER_IP> <PORT> <DEBUG_MODE>")
        sys.exit(1)

    server_ip = sys.argv[1]
    port = int(sys.argv[2])
    debug_flag = int(sys.argv[3])
    is_debug = debug_flag == 1

    protocol_choice = input("Press 1 for TCP, Press 2 for UDP: ")
    is_tcp = protocol_choice == '1'
    server_address = (server_ip, port)

    # Create a socket
    sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM if is_tcp else socket.SOCK_DGRAM)

    # Connect to server for TCP
    if is_tcp:
        sock.connect(server_address)

    debug_mode("Session has been established.", is_debug)
    print("Commands are: bye, change, get, help, put, summary")

    while True:
        command = input("myftp>").strip()

        if command == "bye":
            send_request(sock, server_address, command, is_tcp, is_debug)
            break
        elif command.startswith(("put", "get", "change", "summary")):
            _, filename = command.split(maxsplit=1)
            if command.startswith("put"):
                if not os.path.exists(filename):
                    print("File not found.")
                    continue

                with open(filename, 'rb') as file:
                    file_data = file.read()
                    command += f" {len(file_data)} {file_data.decode('iso-8859-1')}"

            response = send_request(sock, server_address, command, is_tcp, is_debug)
            print(response)

            if command.startswith("get") and response.startswith("OK"):
                _, file_size = response.split()
                file_data = sock.recv(int(file_size))
                with open(filename, 'wb') as file:
                    file.write(file_data)
                print(f"{filename} has been downloaded successfully.")
        else:
            response = send_request(sock, server_address, command, is_tcp, is_debug)
            print(response)

    sock.close()

if __name__ == "__main__":
    main()
