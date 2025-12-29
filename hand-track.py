import asyncio
import websockets
import json
import cv2
import mediapipe as mp
import numpy as np

mp_hands = mp.solutions.hands
hands = mp_hands.Hands(max_num_hands=2, min_detection_confidence=0.7)

mem = {"p": 0.0, "r": 0.0, "t": 0.5}

async def pilot(websocket):
    cap = cv2.VideoCapture(0)
    print("AI ACTIVE: Left Hand = Throttle | Right Hand = Stick")

    try:
        while cap.isOpened():
            success, image = cap.read()
            if not success: continue
            
            image = cv2.flip(image, 1)
            results = hands.process(cv2.cvtColor(image, cv2.COLOR_BGR2RGB))
            
            # Temporary frame values
            fp, fr = 0, 0
            right_hand_visible = False

            if results.multi_hand_landmarks:
                for idx, landmarks in enumerate(results.multi_hand_landmarks):
                    lbl = results.multi_handedness[idx].classification[0].label
                    
                    if lbl == 'Right':
                        right_hand_visible = True
                        # Map Pitch/Roll
                        fp = (0.5 - landmarks.landmark[0].y) * 2.0
                        fr = (landmarks.landmark[5].x - 0.5) * 2.0
                    
                    if lbl == 'Left':
                        d = np.linalg.norm(np.array([landmarks.landmark[0].x, landmarks.landmark[0].y]) - 
                                           np.array([landmarks.landmark[12].x, landmarks.landmark[12].y]))
                        mem["t"] = np.clip((d - 0.1) / 0.3, 0, 1)

            if right_hand_visible:
                mem["p"] = (mem["p"] * 0.4) + (fp * 0.6) 
                mem["r"] = (mem["r"] * 0.4) + (fr * 0.6)
            else:
                mem["p"] *= 0.95
                mem["r"] *= 0.95

            await websocket.send(json.dumps({
                "pitch": float(np.clip(mem["p"], -0.8, 0.8)),
                "roll": float(np.clip(mem["r"], -0.8, 0.8)),
                "yaw": 0,
                "throttle": float(mem["t"])
            }))

            cv2.putText(image, f"Stick: {'OK' if right_hand_visible else 'LOST'} | Thr: {int(mem['t']*100)}%", (10, 30), 1, 1.5, (0,255,0), 2)
            cv2.imshow('AI Pilot', image)
            if cv2.waitKey(1) & 0xFF == 27: break
            await asyncio.sleep(0.01)
    finally:
        cap.release()
        cv2.destroyAllWindows()

async def main():
    async with websockets.serve(pilot, "localhost", 8765):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())