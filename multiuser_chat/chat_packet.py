import json
from chatuicurses import print_message
import socket as soc


# packet is [packet length int bytes + json payload string]
def getPacketBytes(payload: str) -> bytes:
    b = bytes()

    plen = len(payload)

    b += plen.to_bytes(byteorder="big")
    b += payload.encode()

    return b


def getHelloPayload(nick):
    d = {"type": "hello", "nick": f"{nick}"}
    return json.dumps(d)


def getClientToServerChatPayload(message):
    d = {"type": "chat", "message": f"{message}"}
    return json.dumps(d)


def getServerToClientChatPayload(nick, message):
    d = {"type": "chat", "nick": f"{nick}", "message": f"{message}"}
    return json.dumps(d)


def getJoinPayload(nick):
    d = {"type": "join", "nick": f"{nick}"}
    return json.dumps(d)


def getLeavePayload(nick):
    d = {"type": "leave", "nick": f"{nick}"}
    return json.dumps(d)
