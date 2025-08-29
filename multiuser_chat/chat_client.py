import sys
import socket as soc
import select
import chat_utils
import threading
import time
import chat_packet
import json
from chatuicurses import init_windows, read_command, print_message, end_windows


active = True
username = ""
read_sockets = set[soc.socket]()
write_sockets = set[soc.socket]()
threads = list[threading.Thread]()


def check_input(input: str):
    global active

    if input:
        if "/q" == input:
            active = False
        elif "/" == input[0]:
            print_message("Please enter the correct command!")


def chat_sender():
    global active

    while True:
        if not active:
            time.sleep(0.2)
            quit(0)

        _, write_ready, _ = select.select({}, write_sockets, {})

        for to_write in write_ready:
            msg = read_command(f"{username}> ")
            check_input(msg)

            payload = chat_packet.getClientToServerChatPayload(msg)
            packet = chat_packet.getPacketBytes(payload)

            to_write.sendall(packet)


def get_next_packet(socket: soc.socket):
    packetLenByteCount = 2
    buffer = socket.recv(packetLenByteCount)  # receive 2 bytes

    if len(buffer) == 0:
        print_message("None received.")
        socket.close()
        return

    while len(buffer) < packetLenByteCount:
        buffer += socket.recv(packetLenByteCount)

    nextPayloadLength = int.from_bytes(buffer[0 : packetLenByteCount - 1], "big")
    buffer += socket.recv(nextPayloadLength + 1)
    payloadBytes = buffer[packetLenByteCount - 1 : nextPayloadLength + 1]
    data = json.loads(payloadBytes.decode())

    return data


def chat_receiver():
    global active

    while True:
        if not active:
            time.sleep(0.2)
            quit(0)

        read_ready, _, _ = select.select(read_sockets, {}, {})

        for to_read in read_ready:
            packet = get_next_packet(to_read)

            match packet["type"]:
                case "chat":  # type, nick, message
                    print_message(f"{packet["nick"]}: {packet["message"]}")
                case "join":  # type, joiner nick
                    print_message(f"*** {packet["nick"]} has joined the chat.")
                case "leave":  # type, leaver nick
                    print_message(f"*** {packet["nick"]} has left the chat.")


# Make the client socket and connect it to server
def connect_to_server(host: str, port: int):
    global username

    # Make socket
    s = soc.socket()
    s.connect((host, port))

    # Track socket
    read_sockets.add(s)
    write_sockets.add(s)

    # Send hello packet
    pyld = chat_packet.getHelloPayload(username)
    pkt = chat_packet.getPacketBytes(pyld)

    s.sendall(pkt)


def main(argv):
    global username, threads, read_sockets, write_sockets

    try:
        host = argv[1]
        port = int(argv[2])
    except:
        chat_utils.usage("python3 -m chat_client localhost [port]")
        return 1

    init_windows()

    username = read_command('Enter a username ("\q" to exit properly): ')

    connect_to_server(host, port)

    read_thread = threading.Thread(target=chat_receiver, daemon=True)
    write_thread = threading.Thread(target=chat_sender)

    read_thread.start()
    write_thread.start()

    threads.append(read_thread)
    threads.append(write_thread)

    for thread in threads:
        thread.join()

    for s in read_sockets:
        s.close()

    for s in write_sockets:
        s.close()

    time.sleep(0.2)
    end_windows()


if __name__ == "__main__":
    sys.exit(main(sys.argv))
