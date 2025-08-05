SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600

COLOR_MAP = {
    'W': (255, 255, 255),  # White
    'Y': (255, 255, 0),    # Yellow
    'G': (0, 155, 0),      # Green
    'B': (0, 0, 255),      # Blue
    'O': (255, 165, 0),    # Orange
    'R': (183, 18, 52)     # Red
}

FACE_POS = {
    'U': (3, 0),
    'L': (0, 3),
    'F': (3, 3),
    'R': (6, 3),
    'B': (9, 3),
    'D': (3, 6)
}

FACE_ORDER = ['U', 'R', 'F', 'D', 'L', 'B']

MOVE_DESCRIPTIONS = {
    'U': "Turn top face clockwise",
    "U'": "Turn top face counter-clockwise",
    'U2': "Turn top face 180 degrees",
    'D': "Turn bottom face clockwise",
    "D'": "Turn bottom face counter-clockwise",
    'D2': "Turn bottom face 180 degrees",
    'L': "Turn left face clockwise",
    "L'": "Turn left face counter-clockwise",
    'L2': "Turn left face 180 degrees",
    'R': "Turn right face clockwise",
    "R'": "Turn right face counter-clockwise",
    'R2': "Turn right face 180 degrees",
    'F': "Turn front face clockwise",
    "F'": "Turn front face counter-clockwise",
    'F2': "Turn front face 180 degrees",
    'B': "Turn back face clockwise",
    "B'": "Turn back face counter-clockwise",
    'B2': "Turn back face 180 degrees"
}