# Signal Bear Demo

Signal Bear Demo is a small Python project for a height-control classroom task.
It simulates vertical motion with a simple physics model and a PID controller,
then visualizes the result in a Tkinter GUI.

## Features

- Simple vertical dynamics model (`height`, `velocity`, `mass`)
- PID-based control to move height toward a target setpoint
- Interactive Tkinter interface with:
  - Start / Step / Reset controls
  - SUN / CLOUD mode switching
  - Animated bear position on a vertical scene
  - Real-time status text (height, velocity, control output, mode)
- **QR-code command input** via live camera:
  - Scan QR codes to trigger `START`, `STOP`, `SUN`, or `CLOUD` commands
  - Live camera preview embedded in the GUI
  - Background scanning thread keeps the GUI responsive
- Unit tests using `pytest`

## Project Structure

- `flight_bear.py` – vertical motion model (`FlightBear`)
- `signal_pid.py` – PID controller (`SignalPID`)
- `pooh_app.py` – Tkinter GUI entry point (main application)
- `camera_qr.py` – camera / QR-code scanner (`QRScanner`)
- `test_signal_bear.py` – automated tests
- `generate_qr.py` – helper script to generate QR-code images (optional)
- `requirements.txt` – Python dependency list

## Requirements

- Python 3.10+
- A working webcam (for QR scanning)
- Dependencies listed in `requirements.txt`

Install dependencies:

```bash
pip install -r requirements.txt