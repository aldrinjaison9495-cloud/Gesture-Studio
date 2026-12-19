FINGERS = ("Thumb", "Index", "Middle", "Ring", "Pinky")
SIGNS = {
    "10000": "Thumbs up", "01100": "Victory", "10001": "Call me",
    "11000": "Finger gun", "01001": "Rock on", "11001": "I love you",
    "00000": "Fist", "01000": "Pointing", "11111": "Hi / Stop",
    "00001": "Pinky promise",
}


def pattern(points):
    """Use normalized MediaPipe coordinates, as in the two notebooks."""
    leftward = points[12].x < points[20].x
    thumb = (points[4].x <= points[3].x if leftward
             else points[4].x >= points[3].x)
    others = [points[i].y <= points[i-2].y for i in (8, 12, 16, 20)]
    return ''.join('1' if raised else '0' for raised in [thumb, *others])


def classify(bits):
    return SIGNS.get(bits, "Unknown"), bits.count("1")
