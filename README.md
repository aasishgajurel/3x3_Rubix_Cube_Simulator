# Rubik's Cube Simulator

A small desktop Rubik's Cube simulator made with Python and Pygame.

## Run the project

1. Create and activate a virtual environment.
2. Install the required package:

   ```bash
   pip install -r requirements.txt
   ```

3. Start the simulator:

   ```bash
   python main.py
   ```

## Controls

- `R`, `L`, `U`, `D`, `F`, `B`: rotate a face
- `Shift` + a face key: reverse the move
- `Space`: scramble the cube
- `Backspace`: reset the cube
- Arrow keys: rotate the view
- `Home`: reset the view
- Drag a sticker: turn a face
- Drag the background: rotate the view

## Project files

- `main.py`: application window and interface
- `cube.py`: cube pieces, colors and rotation logic
- `renderer.py`: 3D-style cube drawing
- `controls.py`: keyboard and mouse input
- `test_cube.py`: basic cube logic tests
