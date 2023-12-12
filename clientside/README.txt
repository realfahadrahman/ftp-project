File Transfer Client-Server Application

Overview
This application simulates aspects of the File Transfer Protocol (FTP) using Python's stream sockets. It allows the client to upload (put) and download (get) files, as well as rename (change) files on the server. The application supports both TCP and UDP protocols for data transfer.

RequirementsPython 3.x
Basic knowledge of command line operations
Network connectivity between the client and server if not running on localhost
Setup
Server Setup:

Start the server script on a machine.
Note the IP address and port number on which the server is running (default is 127.0.0.1:12345).
Client Setup:

Start the client script on the same or a different machine.
Ensure network connectivity to the server if running on different machines.
Usage

Starting the Server:

    Run the server script:
        python3 server.py
    The server will start listening for client connections on the specified IP and port.

    Using the Client
    Run the client script:
        python3 client.py
    Upon starting, the client will prompt you to choose the protocol (TCP or UDP). Enter your choice and press Enter.

Available Commands:
    Put: Upload a file to the server.
    Command format: put <filename>
    Example: put example.txt
    Get: Download a file from the server.
    Command format: get <filename>
    Example: get example.txt
    Change: Rename a file on the server.
    Command format: change <oldfilename> <newfilename>
    Example: change oldname.txt newname.txt
    Exit: Close the client application.
    Command: exit

File Transfer

Files to be uploaded should be present in the same directory as the client script, or provide the full path.
Downloaded files will be saved in the same directory where the client script is running.

Notes
The server can handle multiple client connections concurrently for TCP.
UDP requests are processed sequentially.
Ensure that the firewall settings allow TCP/UDP connections on the used ports.
For testing purposes, running the server and client on localhost (127.0.0.1) is recommended.

Troubleshooting
If you encounter connection issues, ensure the server IP and port are correctly configured and reachable from the client.
Check for any firewall or network restrictions that might block the specified ports.