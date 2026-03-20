# Hand Gesture Recognition Radio Game

A Python desktop game controlled entirely through **real-time hand gestures** captured via webcam only. The player interacts with a virtual radio interface by physically moving their hand in front of the camera, with gestures mapped to UI controls like volume, station tuning, and power.

Built as an independent project in December 2025, applying computer vision and image processing techniques learned through university coursework. The project was part of a bigger app for a campus Hackaton, later optimised for RaspberryPi integration, composed out of 4 minigames (this was one of them).

---

## How it works

The game uses **MediaPipe Hands** to detect and track 21 hand landmarks in real time from the webcam feed. Custom mathematical utilities then interpret the spatial relationships between those landmarks — distances, angles, finger states — and translate them into game control events rendered through a **PySide6** UI.

```
Webcam feed → MediaPipe landmark detection → Geometry calculations → UI event mapping → PySide6 render
```

---

## Project structure

```
HandGestureGame/
├── image_handling/     # Webcam capture, MediaPipe integration, landmark processing
├── ui_game/            # PySide6 radio UI, game state, control rendering
└── main.py             # Entry point
```

---

## Technical highlights

- **3D distance estimation** — calculates real-world distances between hand landmarks using depth cues from the 2D projection, used to detect pinch gestures and finger spread
- **Hand angle calculation** — computes the rotation angle of the hand relative to the frame to map wrist rotation to the radio tuning dial
- **Finger state detection** — determines which fingers are extended or curled to distinguish between discrete gesture commands
- **Real-time pipeline** — all processing happens per-frame with no buffering, keeping latency low enough for responsive UI interaction

---

## Stack

```
Python · MediaPipe · PySide6 · OpenCV · NumPy
```

---

## Getting started

```bash
# Install dependencies
pip install mediapipe PySide6 opencv-python numpy

# Run the game
python main.py
```

> Requires a working webcam. Tested on Python 3.10+.

---

## Background

This project grew out of an interest in applying **Image Processing** coursework (covered in Year 2) to something interactive and visual. MediaPipe's hand tracking model handles the heavy lifting of landmark detection; the interesting engineering challenge was in the geometry layer — figuring out how to reliably map continuous physical movement to discrete and analogue UI controls without false triggers.

The radio interface was chosen deliberately as a controller metaphor: it has both analogue interactions (turning a dial = wrist rotation) and discrete ones (pressing a button = pinch gesture), which made it a good testbed for different gesture mapping strategies.
