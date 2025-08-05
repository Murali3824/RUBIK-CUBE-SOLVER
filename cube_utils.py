import random
import time
from twophase import solve
import pycuber as pc
from constants import FACE_ORDER, MOVE_DESCRIPTIONS

def generate_scramble(n=20):
    moves = [
        'U', "U'", 'U2', 'D', "D'", 'D2',
        'L', "L'", 'L2', 'R', "R'", 'R2',
        'F', "F'", 'F2', 'B', "B'", 'B2'
    ]
    return ' '.join(random.choice(moves) for _ in range(n))

def get_move_description(move):
    return MOVE_DESCRIPTIONS.get(move, f"Unknown move: {move}")

def cube_to_string(cube):
    face_center_letters = {}
    for face in FACE_ORDER:
        center = cube.get_face(face)[1][1]
        face_center_letters[str(center)] = face
    
    face_string = ''
    for face in FACE_ORDER:
        face_matrix = cube.get_face(face)
        for row in face_matrix:
            for sticker in row:
                sticker_str = str(sticker)
                face_letter = face_center_letters.get(sticker_str, 'X')
                face_string += face_letter
    return face_string

def is_solved(cube):
    try:
        for face in FACE_ORDER:
            matrix = cube.get_face(face)
            center = matrix[1][1]
            for row in matrix:
                for sticker in row:
                    if str(sticker) != str(center):
                        return False
        return True
    except:
        return False

def scramble_cube(visualizer):
    if not visualizer.solving:
        visualizer.scramble = generate_scramble(visualizer.scramble_length)
        scramble_moves = visualizer.scramble.split()
        
        print(f" Scramble ({len(scramble_moves)} moves): {visualizer.scramble}")
        print(" Move descriptions:")
        for i, move in enumerate(scramble_moves[:5]):
            print(f"   {i+1}. {move}: {get_move_description(move)}")
        if len(scramble_moves) > 5:
            print(f"   ... and {len(scramble_moves) - 5} more moves")
        
        visualizer.cube = pc.Cube()
        visualizer.cube(visualizer.scramble)

def solve_cube(visualizer):
    if visualizer.solving or is_solved(visualizer.cube):
        return
    
    cube_str = cube_to_string(visualizer.cube)
    print("Facelet String:", cube_str)
    
    try:
        visualizer.solution = solve(cube_str)
        visualizer.solution_moves = visualizer.solution.split()
        
        print(f" Solution ({len(visualizer.solution_moves)} moves): {visualizer.solution}")
        print(" Solution breakdown (first 10 moves):")
        for i, move in enumerate(visualizer.solution_moves[:10]):
            print(f"   {i+1}. {move}: {get_move_description(move)}")
        if len(visualizer.solution_moves) > 10:
            print(f"   ... and {len(visualizer.solution_moves) - 10} more moves")
        
        visualizer.solving = True
        visualizer.current_move_index = 0
        visualizer.last_animation_time = time.time()
        
    except Exception as e:
        print(" Solver error:", e)

def reset_cube(visualizer):
    visualizer.cube = pc.Cube()
    visualizer.solving = False
    visualizer.paused = False
    visualizer.current_move_index = 0
    visualizer.solution_moves = []
    visualizer.scramble = ""
    print("Cube reset to solved state")

def toggle_pause(visualizer):
    if visualizer.solving:
        visualizer.paused = not visualizer.paused
        print(" Paused" if visualizer.paused else " Resumed")

def adjust_speed(visualizer, delta):
    visualizer.animation_speed = max(0.1, min(5.0, visualizer.animation_speed + delta))
    print(f" Speed: {visualizer.animation_speed:.1f}x")