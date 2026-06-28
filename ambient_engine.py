import time
import mss
import numpy as np
import colorsys

from state import current
from network import send_pixels
from config import (
    NUM_LEDS,
    TOP_LEDS,
    RIGHT_LEDS,
    LEFT_LEDS,
    AMBIENT_FPS,
    EDGE_THICKNESS,
    SATURATION_BOOST,
    BRIGHTNESS_BOOST,
    SMOOTHING,
)

previous_pixels = [(0, 0, 0)] * NUM_LEDS


def enhance_color(r, g, b):
    r /= 255
    g /= 255
    b /= 255

    h, s, v = colorsys.rgb_to_hsv(r, g, b)

    s = min(1.0, s * SATURATION_BOOST)
    v = min(1.0, v * BRIGHTNESS_BOOST)

    r, g, b = colorsys.hsv_to_rgb(h, s, v)
    return int(r * 255), int(g * 255), int(b * 255)


def avg_rgb(region):
    avg = np.mean(region[:, :, :3], axis=(0, 1))

    # MSS gives BGR
    b, g, r = avg[:3]

    return enhance_color(int(r), int(g), int(b))


def sample_horizontal(img, y1, y2, count, reverse=False):
    h, w, _ = img.shape
    result = []

    for i in range(count):
        x1 = int(i * w / count)
        x2 = int((i + 1) * w / count)
        region = img[y1:y2, x1:x2]
        result.append(avg_rgb(region))

    if reverse:
        result.reverse()

    return result


def sample_vertical(img, x1, x2, count, reverse=False):
    h, w, _ = img.shape
    result = []

    for i in range(count):
        y1 = int(i * h / count)
        y2 = int((i + 1) * h / count)
        region = img[y1:y2, x1:x2]
        result.append(avg_rgb(region))

    if reverse:
        result.reverse()

    return result


def smooth(new_pixels):
    global previous_pixels

    out = []

    for old, new in zip(previous_pixels, new_pixels):
        r = old[0] * SMOOTHING + new[0] * (1 - SMOOTHING)
        g = old[1] * SMOOTHING + new[1] * (1 - SMOOTHING)
        b = old[2] * SMOOTHING + new[2] * (1 - SMOOTHING)
        out.append((int(r), int(g), int(b)))

    previous_pixels = out
    return out


def ambient_loop():
    with mss.mss() as sct:
        monitor = sct.monitors[1]

        print("Ambient engine ready.")

        while True:
            if current["system_mode"] != "ambient":
                time.sleep(0.1)
                continue

            shot = np.array(sct.grab(monitor))
            h, w, _ = shot.shape
            edge = EDGE_THICKNESS

            left = sample_vertical(
                shot,
                0,
                edge,
                LEFT_LEDS,
                reverse=True
            )

            top = sample_horizontal(
                shot,
                0,
                edge,
                TOP_LEDS,
                reverse=False
            )

            right = sample_vertical(
                shot,
                w - edge,
                w,
                RIGHT_LEDS,
                reverse=False
            )

            pixels = left + top + right
            pixels = pixels[:NUM_LEDS]

            brightness = current["brightness"] / 100
            pixels = [
                (int(r * brightness), int(g * brightness), int(b * brightness))
                for r, g, b in pixels
            ]

            pixels = smooth(pixels)
            current["ambient_pixels"] = [list(p) for p in pixels]

            current["ambient_tl"] = list(pixels[LEFT_LEDS])
            current["ambient_tr"] = list(pixels[LEFT_LEDS + TOP_LEDS - 1])
            current["ambient_bl"] = list(pixels[0])
            current["ambient_br"] = list(pixels[-1])

            send_pixels(pixels)

            time.sleep(1 / AMBIENT_FPS)