import sys
import socket as soc
import select
import chat_utils
import json
import chat_packet

read_sockets = set()
write_sockets = set()
to_broadcast = list()
client_sockets = dict[soc.socket : bytearray]()
socket_nicks = dict[soc.socket : str]()


# broadcasts message based on type according to the action
# taken by action_socket
def broadcast(action_socket, type, message):
    _, write_ready, _ = select.select({}, write_sockets, {})

    for to_write in write_ready:
        packet = bytes()

        match type:
            case "join":
                payload = chat_packet.getJoinPayload(socket_nicks[action_socket])
                packet = chat_packet.getPacketBytes(payload)
            case "leave":
                payload = chat_packet.getLeavePayload(socket_nicks[action_socket])
                packet = chat_packet.getPacketBytes(payload)
            case "chat":
                payload = chat_packet.getServerToClientChatPayload(
                    socket_nicks[action_socket], message
                )
                packet = chat_packet.getPacketBytes(payload)
            case _:
                chat_utils.log("ERROR", "Using invalid broadcast type")

        to_write.sendall(packet)


def listener_accept(listener_socket: soc.socket):
    global read_sockets, write_sockets, to_broadcast

    chat_utils.log("INFO", "adding new socket.")
    newSoc, _ = listener_socket.accept()

    read_sockets.add(newSoc)
    write_sockets.add(newSoc)


def end_connection(socket):
    chat_utils.log("INFO", "removing inactive socket.")

    read_sockets.remove(socket)
    write_sockets.remove(socket)

    broadcast(socket, "leave", "")


def get_next_packet(socket: soc.socket):
    packetLenByteCount = 2
    buffer = socket.recv(packetLenByteCount)  # receive 2 bytes

    if len(buffer) == 0:
        end_connection(socket)
        return

    while len(buffer) < packetLenByteCount:
        buffer += socket.recv(packetLenByteCount)

    nextPayloadLength = int.from_bytes(buffer[0 : packetLenByteCount - 1], "big")
    buffer += socket.recv(nextPayloadLength + 1)
    payloadBytes = buffer[packetLenByteCount - 1 : nextPayloadLength + 1]
    data = json.loads(payloadBytes.decode())

    return data


def receive_socket(socket: soc.socket):
    global read_sockets, write_sockets, to_broadcast
    try:
        packet = get_next_packet(socket)

        if packet:
            match packet["type"]:
                case "hello":  # type, nick
                    socket_nicks[socket] = packet["nick"]
                    broadcast(socket, "join", "")
                case "chat":  # type, message
                    broadcast(socket, "chat", packet["message"])
                case _:
                    chat_utils.log("ERROR", "detected invalid packet type")

    except Exception as e:
        chat_utils.log("ERROR", f"receiving sockets: exception: {e}")


def main(args):
    global read_sockets, write_sockets, to_broadcast

    try:
        port = int(args[1])
    except:
        chat_utils.usage("python3 -m chat_server [port]")
        return 1

    # Make listener
    listener = soc.socket()
    listener.bind(("localhost", port))
    listener.listen()
    read_sockets.add(listener)

    # Listen
    while True:
        read_ready, _, _ = select.select(read_sockets, write_sockets, {})

        for rsocket in read_ready:
            if rsocket == listener:
                listener_accept(rsocket)
            else:
                receive_socket(rsocket)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
