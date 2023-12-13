t:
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
Check for any firewall or network restrictions that might block the specified ports.change README.txt newREADME.txt