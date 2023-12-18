Overview
This File Transfer Service enables file uploads, downloads, and summary requests between a client and a server using TCP and UDP protocols.

Prerequisites
- Python 3.x installed on your system.
- Basic understanding of TCP/UDP protocols.

Setup
- Clone Repository: Clone or download the project repository to your local machine.
- Open Project Directory: Use an appropriate IDE that support Python.

Running the Server
- Open a terminal window.
- Navigate to the server program directory.
- Run the server using Python: python3 server.py <PORT> <DEBUG_MODE>
  where <PORT>: The port number the server listens on.
        <DEBUG_MODE>: 1 for debug mode, 0 for normal mode.

Running the Client
- Open a new terminal window (separate from the server).
- Navigate to the client program directory.
- Run the client using Python: python client.py <SERVER_IP> <PORT> <COMMAND> <DEBUG_MODE>
  where <SERVER_IP>: IP address of the server.
        <PORT>: Port number of the server.
        <COMMAND>: The command to execute (e.g., put filename.txt, get filename.txt, summary filename.txt).
        <DEBUG_MODE>: 1 for debug mode, 0 for normal mode.

Test Files
- clientfile.txt: in the clientside directory, the file can be used to test put command and transfer the file to the server directory
- numbers.txt: in the serverside directory, the file contain numbers and can be used to test summary command and calculate the maximun, minimum and average of the numbers to the client
- README.txt: in the serverside directory, the file contain overview of the application and can be used to describes how to run and test your client and server as well as test the get command by sending the file to the client

Notes
- Ensure the server is running before starting the client.
- Ensure that both server and client use the same port number
