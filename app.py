import os
import io
import time

import streamlit as st
from gestures import classify, pattern, FINGERS, SIGNS

st.set_page_config(page_title="Gesture Studio", page_icon="✌️", layout="centered")
st.markdown("""
<style>
.block-container {max-width: 920px; padding-top: 4rem}
h1 {letter-spacing:-1.8px}
.eyebrow {font: bold 12px monospace; letter-spacing:2px; color:#53ddc1}
.readout {display:flex; gap:12px; margin:15px 0}
.readout div {background:#161f2e; border-radius:14px; padding:16px; flex:1}
.readout b {display:block; font-size:clamp(20px,4vw,30px); color:#69e7ce}
.readout small {color:#afbdd0}
.fingers {display:flex; gap:5px; flex-wrap:wrap; margin-bottom:16px}
.fingers span {flex:1; padding:8px; text-align:center; font-size:14px;
 border-radius:8px; color:#b2bfd4; background:#202a39}
.fingers .up {background:#163e38; color:#77f5d4}
</style>
<div class="eyebrow">HAND TRACKING &nbsp; / &nbsp; 01</div>
""", unsafe_allow_html=True)
st.title("Gesture Studio")
st.write("Identify a gesture and count raised fingers from one hand.")
mode = st.radio("Input", ["Playground", "Live webcam", "Take photo", "Upload"],
                horizontal=True, label_visibility="collapsed")


def readout(bits):
    name, count = classify(bits) if bits else ("No hand detected", "—")
    chips = ""
    if bits:
        for finger, bit in zip(FINGERS, bits):
            chips += (f'<span class="up">{finger} ↑</span>' if bit == "1"
                      else f'<span>{finger} ↓</span>')
    return f"""<div class="readout"><div><small>Gesture</small><b>{name}</b></div>
    <div><small>Raised fingers</small><b>{count} / 5</b></div></div>
    <div class="fingers">{chips}</div>"""


def set_preset():
    for finger, bit in zip(FINGERS, st.session_state.preset):
        st.session_state[finger] = bit == "1"


def playground():
    st.caption("Simulate a hand pose. Pick a starting gesture, then change individual fingers.")
    st.selectbox("Starting gesture", list(SIGNS), index=1, format_func=SIGNS.get,
                 key="preset", on_change=set_preset)
    if FINGERS[0] not in st.session_state:
        set_preset()
    picked = [col.toggle(f, key=f) for col, f in zip(st.columns(5), FINGERS)]
    bits = ''.join(str(int(x)) for x in picked)
    st.markdown(readout(bits), unsafe_allow_html=True)
    if bits not in SIGNS:
        st.caption("This combination is outside the ten saved gestures.")


def detect(rgb, model, mp, draw):
    hands = model.process(rgb).multi_hand_landmarks
    if not hands:
        return None
    if draw:
        utils = mp.solutions.drawing_utils
        utils.draw_landmarks(rgb, hands[0], mp.solutions.hands.HAND_CONNECTIONS,
                             utils.DrawingSpec((100, 255, 209), 2, 4),
                             utils.DrawingSpec((250, 239, 180), 2))
    return pattern(hands[0].landmark)


def browser_camera(draw, cv2, mp):
    import av
    from streamlit_webrtc import webrtc_streamer, WebRtcMode

    st.caption("Click START and allow camera access in your browser.")
    st.caption("If the connection fails, try Take photo or the local OpenCV launcher.")
    rtc = {"iceServers": [{"urls": ["stun:stun.l.google.com:19302"]}]}
    # Optional TURN credentials supplied through Streamlit secrets.
    try:
        turn = st.secrets.get("turn")
    except (FileNotFoundError, st.errors.StreamlitSecretNotFoundError):
        turn = None
    if turn:
        rtc["iceServers"].append({"urls": turn["urls"],
                                  "username": turn["username"],
                                  "credential": turn["credential"]})

    def process(frame):
        image = frame.to_ndarray(format="bgr24")
        rgb = cv2.cvtColor(cv2.flip(image, 1), cv2.COLOR_BGR2RGB)
        # Per-frame model avoids sharing mutable MediaPipe state across sessions.
        with mp.solutions.hands.Hands(static_image_mode=True, max_num_hands=1) as model:
            bits = detect(rgb, model, mp, draw)
        image = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
        name, count = classify(bits) if bits else ("No hand detected", "-")
        cv2.rectangle(image, (0, 0), (image.shape[1], 76), (22, 31, 46), -1)
        cv2.putText(image, str(name), (12, 30), cv2.FONT_HERSHEY_SIMPLEX,
                    0.7, (193, 221, 83), 2, cv2.LINE_AA)
        cv2.putText(image, f"Raised fingers: {count} / 5", (12, 60),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1, cv2.LINE_AA)
        return av.VideoFrame.from_ndarray(image, format="bgr24")

    webrtc_streamer(key=f"gesture-browser-{draw}", mode=WebRtcMode.SENDRECV,
                    rtc_configuration=rtc,
                    media_stream_constraints={"video": {"width": {"ideal": 640},
                        "height": {"ideal": 480}, "frameRate": {"ideal": 15}}, "audio": False},
                    video_frame_callback=process, async_processing=True)


def vision():
    import cv2
    import mediapipe as mp
    import numpy as np
    from PIL import Image, ImageOps

    st.caption("Keep one hand upright, palm facing the camera, with your wrist in view.")
    draw = st.toggle("Show landmarks", True)
    Hands = mp.solutions.hands.Hands
    if mode == "Live webcam":
        if os.getenv("GESTURE_LOCAL") == "1":
            source = st.radio("Camera method", ["Local OpenCV", "Browser webcam"], horizontal=True)
        else:
            source = "Browser webcam"
        if source == "Browser webcam":
            browser_camera(draw, cv2, mp)
            return
        st.info("Using the local computer camera.")
        device = st.selectbox("Camera index", [0, 1, 2])
        if not st.button("Start camera", type="primary"):
            return
        st.button("Stop camera")
        output, preview = st.empty(), st.empty()
        camera = cv2.VideoCapture(device)
        try:
            if not camera.isOpened():
                st.warning("Camera unavailable. Check permissions, close other camera apps or try another index.")
                return
            with Hands(max_num_hands=1) as model:
                last = object()
                while True:
                    ok, frame = camera.read()
                    if not ok:
                        st.warning("Camera disconnected. Start again to reconnect.")
                        break
                    rgb = cv2.cvtColor(cv2.flip(frame, 1), cv2.COLOR_BGR2RGB)
                    bits = detect(rgb, model, mp, draw)
                    if bits != last:
                        output.markdown(readout(bits), unsafe_allow_html=True)
                        last = bits
                    preview.image(rgb, use_container_width=True)
                    time.sleep(0.04)
        finally:
            camera.release()
        return
    photo = (st.camera_input("Capture a hand pose") if mode == "Take photo" else
             st.file_uploader("Choose a hand photo", type=["png", "jpg", "jpeg"]))
    if photo is None:
        return
    with Image.open(photo) as im:
        if im.width * im.height > 25000000:
            st.warning("Please choose an image under 25 megapixels.")
            return
        im.thumbnail((1000, 1000))
        rgb = np.array(ImageOps.exif_transpose(im).convert("RGB"))
    with Hands(static_image_mode=True, max_num_hands=1) as model:
        bits = detect(rgb, model, mp, draw)
    st.markdown(readout(bits), unsafe_allow_html=True)
    st.image(rgb, use_container_width=True)
    if bits:
        buffer = io.BytesIO()
        Image.fromarray(rgb).save(buffer, "PNG")
        st.download_button("Save displayed image", buffer.getvalue(), "hand.png", "image/png")
    else:
        st.info("Try brighter light and include all fingertips.")


if mode == "Playground":
    playground()
else:
    try:
        vision()
    except (ImportError, AttributeError, OSError, RuntimeError, ValueError) as error:
        st.error(f"Unable to process input. {error}")
        st.caption("Check the image or camera and install the versions in requirements.txt.")

with st.expander("Guide to all 10 gestures"):
    for bits, name in SIGNS.items():
        raised = ", ".join(f for f, b in zip(FINGERS, bits) if b == "1")
        st.write(f"**{name}** · {raised or 'All fingers closed'}")
    st.caption("Labels describe finger combinations. A sideways thumb can also register as Thumbs up.")
st.caption("Built by Aldrin Jaison   ·   MediaPipe Hands + OpenCV")
