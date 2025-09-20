import cv2
import mediapipe as mp
import pyautogui
import time

# Init
cap = cv2.VideoCapture(0)
hands = mp.solutions.hands.Hands(max_num_hands=1)
draw = mp.solutions.drawing_utils
scroll_cooldown = time.time()

def count_fingers(hand_landmarks):
    fingers = []

    # Thumb
    if hand_landmarks.landmark[4].x < hand_landmarks.landmark[3].x:
        fingers.append(1)
    else:
        fingers.append(0)

    # 4 Fingers (Index to Pinky)
    for tip_id in [8, 12, 16, 20]:
        if hand_landmarks.landmark[tip_id].y < hand_landmarks.landmark[tip_id - 2].y:
            fingers.append(1)
        else:
            fingers.append(0)

    return fingers

while True:
    success, frame = cap.read()
    if not success:
        break

    frame = cv2.flip(frame, 1)
    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    results = hands.process(rgb)

    if results.multi_hand_landmarks:
        for hand_landmarks in results.multi_hand_landmarks:
            draw.draw_landmarks(frame, hand_landmarks, mp.solutions.hands.HAND_CONNECTIONS)
            fingers = count_fingers(hand_landmarks)
            current_time = time.time()

            if current_time - scroll_cooldown > 0.8:  # ~1 second cooldown
                if fingers == [0, 1, 0, 0, 0]:
                    pyautogui.scroll(300)
                    print("Scroll Up ⬆️ (Index Finger)")
                    scroll_cooldown = current_time

                elif fingers == [1, 1, 1, 1, 1]:
                    pyautogui.scroll(-300)
                    print("Scroll Down ⬇️ (Full Palm)")
                    scroll_cooldown = current_time

                elif fingers == [0, 0, 0, 0, 0]:
                    print("🛑 No Scroll (Fist)")

    cv2.imshow("Gesture Scroll Controller", frame)
    if cv2.waitKey(1) == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
