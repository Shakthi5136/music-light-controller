import socket
from config import ESP_IP, ESP_PORT

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def send_rgb(r, g, b):
    msg = f"{int(r)},{int(g)},{int(b)}"
    sock.sendto(msg.encode(), (ESP_IP, ESP_PORT))

def send_pixels(pixels):
    data = bytearray()
    data.append(ord("P"))

    for r, g, b in pixels:
        data.append(max(0, min(255, int(r))))
        data.append(max(0, min(255, int(g))))
        data.append(max(0, min(255, int(b))))

    sock.sendto(data, (ESP_IP, ESP_PORT))