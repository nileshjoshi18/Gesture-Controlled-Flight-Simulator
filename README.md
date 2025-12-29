AI Gesture-Controlled Flight Interface (GeoFS Bridge)
A real-time, cross-process flight control system that allows users to pilot aircraft in the GeoFS Flight Simulator using hand gestures. This project leverages Computer Vision to replace traditional joystick hardware with a virtual "Fly-By-Wire" interface.

🛠️ The Tech Stack
Backend: Python 3.x (Asynchronous Control Loop)

Vision: MediaPipe Hands (21-point landmark extraction)

Communication: WebSockets (Low-latency full-duplex bridge)

Frontend: JavaScript (Tampermonkey / DOM Injection)

Signal Processing: NumPy (Low-pass filtering and coordinate normalization)

🏗️ System Architecture
The project is divided into two primary environments:

1. The Vision Server (Python)
The "Brain" of the system. It processes the webcam feed at 30-60 FPS, classifies hand identity (Left vs. Right), and calculates control vectors.

Right Hand: Mapped to the flight stick (Pitch/Roll).

Left Hand: Uses a "Fist-to-Palm" distance algorithm to modulate the Throttle.

State Persistence: Implements a memory-buffer to maintain aircraft stability during sensor occlusion (hand leaving the frame).

2. The Injection Client (JavaScript)
A custom Tampermonkey script that "hijacks" the GeoFS engine.

Hardware Override: Disables native keyboard/mouse listeners to allow AI priority.

Physics Injection: Directly writes to the simulation's controls object.

Stability Management: Includes logic to suppress game-engine Autopilot conflicts.

🚀 Engineering Challenges Solved
Latency Mitigation: Bypassed standard HTTP overhead by using WebSockets, achieving sub-10ms transmission latency.

Sensor Noise: Implemented a Low-Pass Filter to smooth human hand tremors into fluid aerodynamic movements.

Cross-Sandbox Communication: Solved the problem of a local Python script communicating with a secure browser environment using a local server bridge.

📋 Installation & Usage
Dependencies:

Bash

pip install mediapipe opencv-python websockets numpy
Browser Setup:

Install the Tampermonkey extension.

Create a new script and paste the geofs_bridge.js code.

Run:

Open GeoFS in your browser.

Run the Python script: python controller.py.

Once the terminal says "AI ACTIVE," move your hands to take control.
