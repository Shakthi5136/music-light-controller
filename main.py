import threading
from flask import Flask, render_template, jsonify, request

from state import current
from moods import MOODS
from network import send_rgb
from audio_engine import audio_loop
from ambient_engine import ambient_loop
import io
import mss
from PIL import Image
from flask import Response

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("index.html", moods=MOODS)


@app.route("/ambient")
def ambient():
    return render_template("ambient.html")

@app.route("/calibrate")
def calibrate():
    return render_template("calibrate.html")    


@app.route("/data")
def data():
    return jsonify(current)


@app.route("/mode")
def mode():
    m = request.args.get("mode")
    if m in ["music", "ambient"]:
        current["system_mode"] = m
    return jsonify(current)


@app.route("/set_mood")
def set_mood():
    mood = request.args.get("mood")
    if mood in MOODS:
        current["mood"] = mood
    return jsonify({"ok": True, "mood": current["mood"]})


@app.route("/control")
def control():
    if request.args.get("brightness"):
        current["brightness"] = int(request.args.get("brightness"))

    if request.args.get("sensitivity"):
        current["sensitivity"] = int(request.args.get("sensitivity"))

    return jsonify(current)

@app.route("/screenshot")
def screenshot():
    with mss.mss() as sct:
        monitor = sct.monitors[1]
        img = sct.grab(monitor)

        image = Image.frombytes("RGB", img.size, img.bgra, "raw", "BGRX")
        image.thumbnail((900, 506))

        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=70)
        buffer.seek(0)

        return Response(buffer.read(), mimetype="image/jpeg")


@app.route("/test")
def test():
    send_rgb(255, 0, 0)
    return jsonify({"ok": True})


if __name__ == "__main__":
    threading.Thread(target=audio_loop, daemon=True).start()
    threading.Thread(target=ambient_loop, daemon=True).start()

    app.run(host="127.0.0.1", port=5000, debug=False)