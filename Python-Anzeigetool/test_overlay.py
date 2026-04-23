import socket

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 5000))
sock.settimeout(10)

print("Warte auf Daten...")
try:
    data, addr = sock.recvfrom(65535)
    print(f"Daten empfangen von {addr}: {data[:200]}")
except socket.timeout:
    print("Timeout - keine Daten empfangen")