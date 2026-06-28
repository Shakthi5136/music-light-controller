import time
import mss
import numpy as np

from state import current
from network import send_ambient


def avg_region(img, x1, y1, x2, y2):
    region = img[y1:y2, x1:x2, :3]
    avg = np.mean(region, axis=(0, 1))

    # MSS gives BGR, convert to RGB
    b, g, r = avg
    return int(r), int(g), int(b)


def ambient_loop():
    with mss.mss() as sct:
        monitor = sct.monitors[1]

        while True:
            if current["system_mode"] != "ambient":
                time.sleep(0.1)
                continue

            shot = np.array(sct.grab(monitor))

            h, w, _ = shot.shape
            size = 120

            tl = avg_region(shot, 0, 0, size, size)
            tr = avg_region(shot, w - size, 0, w, size)
            bl = avg_region(shot, 0, h - size, size, h)
            br = avg_region(shot, w - size, h - size, w, h)

            brightness = current["brightness"] / 100

            tl = [int(c * brightness) for c in tl]
            tr = [int(c * brightness) for c in tr]
            bl = [int(c * brightness) for c in bl]
            br = [int(c * brightness) for c in br]

            current["ambient_tl"] = tl
            current["ambient_tr"] = tr
            current["ambient_bl"] = bl
            current["ambient_br"] = br

            send_ambient(tl, tr, bl, br)

            time.sleep(0.04)