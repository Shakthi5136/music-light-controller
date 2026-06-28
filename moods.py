import random

def mood_color(mood, bass, mid, treble):
    if mood == "raw":
        return bass, mid, treble

    if mood == "rave":
        return bass, treble, mid

    if mood == "fire":
        # Warm orange fire glow only
        energy = max(bass, mid)

        # Base orange background
        r = 180
        g = 45
        b = 0

        # Flicker using music energy
        flicker = random.randint(-20, 25)

        r = 180 + (energy // 4) + flicker
        g = 35 + (energy // 6) + random.randint(-10, 15)
        b = 0

        # Bass hit = hotter orange/yellow glow
        if bass > 210:
            r = 255
            g = random.randint(80, 130)
            b = 0

        r = max(120, min(255, r))
        g = max(20, min(140, g))
        b = 0

        return r, g, b

    if mood == "ocean":
        return 0, mid, max(bass, treble)

    if mood == "calm":
        return bass // 10, mid // 3, max(40, treble // 2)

    if mood == "thunder":
        return (255, 255, 255) if bass > 220 else (5, 5, treble)

    if mood == "romantic":
        return max(90, bass), mid // 12, max(50, treble // 2)

    if mood == "cyberpunk":
        return max(bass, treble), 0, max(mid, treble)

    if mood == "matrix":
        return 0, max(mid, treble), 0

    if mood == "ice":
        return treble // 2, mid, 255

    if mood == "sunset":
        return max(120, bass), mid // 2, treble // 8

    if mood == "police":
        return (255, 0, 0) if bass > mid else (0, 0, 255)

    return bass, mid, treble


MOODS = [
    "raw",
    "rave",
    "fire",
    "ocean",
    "calm",
    "thunder",
    "romantic",
    "cyberpunk",
    "matrix",
    "ice",
    "sunset",
    "police",
]