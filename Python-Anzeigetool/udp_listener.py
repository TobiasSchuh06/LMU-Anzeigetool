import socket
import json

def listen_udp(ip="0.0.0.0", port=5000):
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.bind((ip, port))
    print(f"Listening on {ip}:{port}...")

    while True:
        data, addr = sock.recvfrom(65535)
        try:
            parsed = json.loads(data.decode())
            #print(f"[UDP] Von {addr}: {json.dumps(parsed, indent=2)}")
            yield parsed
        except Exception as e:
            print(f"[UDP] Fehler: {e}")
            continue