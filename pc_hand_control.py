import cv2
import mediapipe as mp
import serial
import time
import argparse

parser = argparse.ArgumentParser()
parser.add_argument(
    "--port", required=True, help="COM port, e.g. COM3", default="COM15"
)
parser.add_argument("--baud", type=int, default=115200)
parser.add_argument("--camera", type=int, default=0)
parser.add_argument(
    "--threshold", type=int, default=7, help="frames required to stabilize count"
)
args = parser.parse_args()

try:
    ser = serial.Serial(args.port, args.baud, timeout=1)
    time.sleep(2)
except Exception as e:
    print("Failed to open serial port:", e)
    raise SystemExit(1)

mp_hands = mp.solutions.hands
mp_draw = mp.solutions.drawing_utils

cap = cv2.VideoCapture(args.camera)
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=2,
    min_detection_confidence=0.2,
    min_tracking_confidence=0.2,
)


def count_fingers_single(landmarks, handedness_label):
    tips = [4, 8, 12, 16, 20]
    count = 0
    # Thumb: compare x depending on handedness (non-flipped image)
    thumb_tip = landmarks[tips[0]]
    thumb_ip = landmarks[3]
    if handedness_label == "Right":
        if thumb_tip.x < thumb_ip.x:
            count += 1
    else:
        if thumb_tip.x > thumb_ip.x:
            count += 1
    # Other fingers: tip.y < pip.y -> extended (y increases downward)
    finger_pairs = [(8, 6), (12, 10), (16, 14), (20, 18)]
    for tip_i, pip_i in finger_pairs:
        if landmarks[tip_i].y < landmarks[pip_i].y:
            count += 1
    return count


stable_count = 0
last_reported = None
last_sent = None

try:
    while True:
        ret, frame = cap.read()
        if not ret:
            print("No camera frame")
            break
        frame = cv2.flip(frame, 1)  # mirror view for user
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        results = hands.process(rgb)
        total_fingers = 0

        if results.multi_hand_landmarks:
            for idx, handLms in enumerate(results.multi_hand_landmarks):
                label = "Unknown"
                if results.multi_handedness:
                    label = results.multi_handedness[idx].classification[0].label
                total_fingers += count_fingers_single(handLms.landmark, label)
                mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

        # clamp 0..8
        total_fingers = max(0, min(8, total_fingers))

        # debounce/stabilize
        if total_fingers == last_reported:
            stable_count += 1
        else:
            stable_count = 0
        last_reported = total_fingers

        if stable_count >= args.threshold and total_fingers != last_sent:
            # Kirim 0 jika tidak ada jari (0) atau tidak valid
            # Kirim 1-8 jika valid
            to_send = str(total_fingers).encode()
            try:
                ser.write(to_send)
                if total_fingers == 0:
                    print(f"Sent: 0 (Stop - no fingers detected)")
                else:
                    print(f"Sent: {total_fingers}")
                last_sent = total_fingers
            except Exception as e:
                print("Serial write error:", e)

        # overlay text
        status = "STOP" if total_fingers == 0 else "ACTIVE"
        cv2.putText(
            frame,
            f"Fingers: {total_fingers} [{status}]",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            1,
            (0, 255, 0) if total_fingers > 0 else (0, 0, 255),
            2,
        )
        cv2.imshow("Hand control (press q to quit)", frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord("q"):
            break

finally:
    cap.release()
    cv2.destroyAllWindows()
    try:
        ser.close()
    except:
        pass
