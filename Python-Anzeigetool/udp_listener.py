import socket
import json

def listen_udp(ip="127.0.0.1", port=5000):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((ip, port))

    while True:
        data, _ = sock.recvfrom(65535)

        try:
            yield json.loads(data.decode())
        except:
            continue