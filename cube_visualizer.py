import pygame
import time
import math
import pycuber as pc
from constants import SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_MAP, FACE_POS, FACE_ORDER
from ui_components import create_buttons, draw_ui, draw_help_overlay
from cube_utils import generate_scramble, cube_to_string, is_solved, scramble_cube, solve_cube, reset_cube, toggle_pause, adjust_speed, get_move_description

class CubeVisualizer:
    def __init__(self):
        self.cube = pc.Cube()
        self.scramble = ""
        self.solution = ""
        self.solving = False
        self.paused = False
        self.animation_speed = 0.3
        self.current_move_index = 0
        self.solution_moves = []
        self.show_help = False
        self.show_move_descriptions = True
        self.scramble_length = 20
        
        # Animation properties
        self.animating = False
        self.animation_progress = 0
        self.animation_duration = 0.3
        self.last_animation_time = 0
        
        # UI elements
        self.buttons = create_buttons()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Enhanced Rubik's Cube Solver")
        
    def draw_cube_with_animation(self):
        self.screen.fill((30, 30, 30))
        size, margin = 35, 80
        
        # Add subtle glow effect during solving
        if self.solving and not self.paused:
            glow_intensity = int(20 + 10 * math.sin(time.time() * 3))
            glow_color = (glow_intensity, glow_intensity, glow_intensity + 20)
        else:
            glow_color = (40, 40, 40)
        
        for face in FACE_ORDER:
            matrix = self.cube.get_face(face)
            fx, fy = FACE_POS[face]
            
            for i in range(3):
                for j in range(3):
                    sticker = matrix[i][j]
                    sticker_name = str(sticker).upper()
                    
                    # Find color
                    color = (50, 50, 50)  # fallback
                    for key in COLOR_MAP:
                        if key in sticker_name:
                            color = COLOR_MAP[key]
                            break
                    
                    # Calculate position
                    x = (fx + j) * size + margin
                    y = (fy + i) * size + margin
                    
                    # Draw glow background
                    pygame.draw.rect(self.screen, glow_color,
                                   pygame.Rect(x - 2, y - 2, size + 2, size + 2))
                    
                    # Draw sticker with 3D effect
                    pygame.draw.rect(self.screen, color,
                                   pygame.Rect(x, y, size - 4, size - 4))
                    
                    # Add highlight for 3D effect
                    highlight_color = tuple(min(255, c + 40) for c in color)
                    pygame.draw.line(self.screen, highlight_color, (x, y), (x + size - 4, y), 2)
                    pygame.draw.line(self.screen, highlight_color, (x, y), (x, y + size - 4), 2)
                    
                    # Add shadow
                    shadow_color = tuple(max(0, c - 40) for c in color)
                    pygame.draw.line(self.screen, shadow_color,
                                   (x + size - 4, y), (x + size - 4, y + size - 4), 2)
                    pygame.draw.line(self.screen, shadow_color,
                                   (x, y + size - 4), (x + size - 4, y + size - 4), 2)
                    
                    # Border
                    pygame.draw.rect(self.screen, (0, 0, 0),
                                   pygame.Rect(x, y, size - 4, size - 4), 1)
    
    def update_solving_animation(self):
        if not self.solving or self.paused or self.current_move_index >= len(self.solution_moves):
            return
        
        current_time = time.time()
        if current_time - self.last_animation_time >= (0.6 / self.animation_speed):
            move = self.solution_moves[self.current_move_index]
            move_desc = get_move_description(move)
            print(f" Move {self.current_move_index + 1}/{len(self.solution_moves)}: {move} ({move_desc})")
            
            self.cube(move)
            self.current_move_index += 1
            self.last_animation_time = current_time
            
            if self.current_move_index >= len(self.solution_moves):
                self.solving = False
                print(" Solving complete!")
    
    def handle_click(self, pos):
        if self.show_help:
            self.show_help = False
            print("DEBUG: Help overlay closed")
            return
        
        for button_name, rect in self.buttons.items():
            if rect.collidepoint(pos):
                print(f"DEBUG: Clicked button: {button_name}")  # Debug print
                if button_name == 'scramble' and not self.solving:
                    scramble_cube(self)
                elif button_name == 'solve' and not self.solving and not is_solved(self.cube):
                    solve_cube(self)
                elif button_name == 'reset':
                    reset_cube(self)
                elif button_name == 'pause' and self.solving:
                    toggle_pause(self)
                elif button_name == 'speed_up':
                    adjust_speed(self, 0.2)
                elif button_name == 'speed_down':
                    adjust_speed(self, -0.2)
                elif button_name == 'help':
                    self.show_help = True
                    print("DEBUG: Help overlay opened")
                break
    
    def handle_keypress(self, key):
        if key == pygame.K_ESCAPE or key == pygame.K_h:
            self.show_help = not self.show_help
            print(f"DEBUG: Help overlay toggled to {self.show_help}")
        elif not self.show_help:
            if key == pygame.K_SPACE and not self.solving:
                scramble_cube(self)
            elif key == pygame.K_RETURN and not self.solving and not is_solved(self.cube):
                solve_cube(self)
            elif key == pygame.K_r:
                reset_cube(self)
            elif key == pygame.K_p and self.solving:
                toggle_pause(self)
            elif key == pygame.K_UP:
                adjust_speed(self, 0.2)
            elif key == pygame.K_DOWN:
                adjust_speed(self, -0.2)
            elif pygame.K_1 <= key <= pygame.K_9:
                self.scramble_length = (key - pygame.K_0) * 10
                print(f" Scramble length set to {self.scramble_length}")
    
    def run(self):
        clock = pygame.time.Clock()
        print(" Enhanced Rubik's Cube Solver Started!")
        print(" Press H for help and controls")
        print(" Move descriptions are always shown")
        
        running = True
        while running:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    self.handle_click(event.pos)
                elif event.type == pygame.KEYDOWN:
                    self.handle_keypress(event.key)
            
            self.update_solving_animation()
            self.draw_cube_with_animation()
            draw_ui(self)
            
            pygame.display.flip()
            clock.tick(60)
        
        pygame.quit()
        print(" Thanks for using the Enhanced Rubik's Cube Solver!")