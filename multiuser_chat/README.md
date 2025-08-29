# Multiuser Chat

For https://beej.us/guide/bgnet0/html/#project-multiuser-chat-client-and-server.

1.  Make sure you've set up your python venv.
2.  Install requirements with `pip install -r requirements.txt`
3.  Run server with `python3 -m chat_server 8080`
4.  Run client with `python3 -m chat_client localhost 8080`. Exit by typing and entering "\q"

## Sample

![alt text](./sample.png)

## Requirements

General:

-   [x] Use JSON

Server:

-   [x] Listen on a certain port
-   [x] Broadcast data to all sockets
-   [x] Use usernames
-   [x] Handle socket connections/disconnection/payloads

Client:

-   [x] Connect to server listening port
-   [x] Send data to server
-   [x] Add usernames
-   [x] Make a TUI to clean up interface (use beej-provided code)
-   [x] Allow for simultaneous typing and receiving w/ multithreading
