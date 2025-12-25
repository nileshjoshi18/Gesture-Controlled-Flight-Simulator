import asyncio
import websockets
import json
import cv2
import mediapipe as mp
import numpy as np

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(
    static_image_mode=False,
    max_num_hands=1,
    min_detection_confidence=0.7,
    min_tracking_confidence=0.7
)
mp_draw = mp.solutions.drawing_utils

async def flight_controller(websocket):
    cap = cv2.VideoCapture(0)

    try:
        while cap.isOpened():
            success, image = cap.read()
            if not success: continue

            # Flip and convert for MediaPipe
            image = cv2.flip(image, 1)
            results = hands.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))

            # Default values (neutral flight)
            p, r, y = 0, 0, 0

            if results.multi_hand_landmarks:
                for hand_landmarks in results.multi_hand_landmarks:
                    mp_draw.draw_landmarks(image, hand_landmarks, mp_hands.HAND_CONNECTIONS)

                    # Get key point
                    wrist = hand_landmarks.landmark[0]
                    index_mcp = hand_landmarks.landmark[5]
                    index_tip = hand_landmarks.landmark[8]
                    thumb_tip = hand_landmarks.landmark[4]
                    pinky_tip = hand_landmarks.landmark[20]
                    p = (0.5 - wrist.y) * 2.5 
                    # Tilt hand left/right
                    r = (index_mcp.x - 0.5) * 2.5
                    # Spread hand wide to increase yaw
                    y = (thumb_tip.x - pinky_tip.x) - 0.3 

            # Rigorous Clipping (Stay within simulator limits)
            p = np.clip(p, -0.8, 0.8)
            r = np.clip(r, -0.8, 0.8)
            y = np.clip(y, -0.4, 0.4)
            await websocket.send(json.dumps({"pitch": p, "roll": r, "yaw": y}))
            cv2.putText(image, f"AI Pitch: {p:.2f}", (10, 30), 1, 1.5, (0, 255, 0), 2)
            cv2.putText(image, f"AI Roll:  {r:.2f}", (10, 70), 1, 1.5, (0, 255, 0), 2)
            cv2.imshow('MediaPipe Flight Control', image)

            if cv2.waitKey(1) & 0xFF == 27: break
            await asyncio.sleep(0.01)

    finally:
        cap.release()
        cv2.destroyAllWindows()

async def main():
    async with websockets.serve(flight_controller, "localhost", 8765):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())