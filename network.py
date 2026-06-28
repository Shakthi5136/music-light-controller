import socket
from config import ESP_IP, ESP_PORT

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

def send_rgb(r, g, b):
    message = f"{int(r)},{int(g)},{int(b)}"
    sock.sendto(message.encode(), (ESP_IP, ESP_PORT))

def send_ambient(tl, tr, bl, br):
    message = (
        f"A,"
        f"{tl[0]},{tl[1]},{tl[2]},"
        f"{tr[0]},{tr[1]},{tr[2]},"
        f"{br[0]},{br[1]},{br[2]},"
        f"{bl[0]},{bl[1]},{bl[2]}"
    )
    sock.sendto(message.encode(), (ESP_IP, ESP_PORT))