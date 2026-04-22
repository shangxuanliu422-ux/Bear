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
- Unit tests using `pytest`

## Project Structure

- `flight_bear.py`: vertical motion model (`FlightBear`)
- `signal_pid.py`: PID controller (`SignalPID`)
- `pooh_app.py`: Tkinter GUI entry point
- `test_signal_bear.py`: automated tests
- `requirements.txt`: Python dependency list

## Requirements

- Python 3.10+
- Dependencies listed in `requirements.txt`

Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the App

```bash
python pooh_app.py
```

## Run Tests

```bash
pytest
```

## Notes

The controller and physics are simplified for clarity, not for high-fidelity simulation.
