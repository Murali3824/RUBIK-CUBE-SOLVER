import pygame
import random
from twophase import solve  # from cube-solver package
import pycuber as pc
import time
import math

# Pygame setup
pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 800, 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Enhanced Rubik's Cube Solver")
font = pygame.font.Font(None, 24)
small_font = pygame.font.Font(None, 18)

# Color mapping for facelets
COLOR_MAP = {
    'W': (255, 255, 255),  # White
    'Y': (255, 255, 0),    # Yellow
    'G': (0, 155, 0),      # Green
    'B': (0, 0, 255),      # Blue
    'O': (255, 165, 0),    # Orange
    'R': (183, 18, 52)     # Red
}

# Face positions on screen
FACE_POS = {
    'U': (3, 0),
    'L': (0, 3),
    'F': (3, 3),
    'R': (6, 3),
    'B': (9, 3),
    'D': (3, 6)
}

FACE_ORDER = ['U', 'R', 'F', 'D', 'L', 'B']

# Move descriptions for better understanding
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
        self.show_move_descriptions = True  # Always show move descriptions
        self.scramble_length = 20
        
        # Animation properties
        self.animating = False
        self.animation_progress = 0
        self.animation_duration = 0.3
        self.last_animation_time = 0
        
        # UI elements
        self.buttons = self.create_buttons()
        
    def create_buttons(self):
        button_y = SCREEN_HEIGHT - 80
        return {
            'scramble': pygame.Rect(20, button_y, 100, 30),
            'solve': pygame.Rect(140, button_y, 100, 30),
            'reset': pygame.Rect(260, button_y, 100, 30),
            'pause': pygame.Rect(380, button_y, 100, 30),
            'speed_up': pygame.Rect(500, button_y, 30, 30),
            'speed_down': pygame.Rect(540, button_y, 30, 30),
            'help': pygame.Rect(SCREEN_WIDTH - 60, 20, 40, 30)
        }
    
    def generate_scramble(self, n=None):
        if n is None:
            n = self.scramble_length
        moves = [
            'U', "U'", 'U2', 'D', "D'", 'D2',
            'L', "L'", 'L2', 'R', "R'", 'R2',
            'F', "F'", 'F2', 'B', "B'", 'B2'
        ]
        return ' '.join(random.choice(moves) for _ in range(n))
    
    def get_move_description(self, move):
        """Get human-readable description of a move"""
        return MOVE_DESCRIPTIONS.get(move, f"Unknown move: {move}")
    
    def draw_cube_with_animation(self):
        screen.fill((30, 30, 30))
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
                    pygame.draw.rect(screen, glow_color,
                                   pygame.Rect(x - 2, y - 2, size + 2, size + 2))
                    
                    # Draw sticker with 3D effect
                    pygame.draw.rect(screen, color,
                                   pygame.Rect(x, y, size - 4, size - 4))
                    
                    # Add highlight for 3D effect
                    highlight_color = tuple(min(255, c + 40) for c in color)
                    pygame.draw.line(screen, highlight_color, (x, y), (x + size - 4, y), 2)
                    pygame.draw.line(screen, highlight_color, (x, y), (x, y + size - 4), 2)
                    
                    # Add shadow
                    shadow_color = tuple(max(0, c - 40) for c in color)
                    pygame.draw.line(screen, shadow_color, 
                                   (x + size - 4, y), (x + size - 4, y + size - 4), 2)
                    pygame.draw.line(screen, shadow_color, 
                                   (x, y + size - 4), (x + size - 4, y + size - 4), 2)
                    
                    # Border
                    pygame.draw.rect(screen, (0, 0, 0),
                                   pygame.Rect(x, y, size - 4, size - 4), 1)
    
    def draw_ui(self):
        # Draw buttons
        button_color = (70, 70, 70)
        button_hover_color = (90, 90, 90)
        text_color = (255, 255, 255)
        
        mouse_pos = pygame.mouse.get_pos()
        
        # Button styling function
        def draw_button(rect, text, active=True):
            color = button_hover_color if rect.collidepoint(mouse_pos) and active else button_color
            if not active:
                color = (50, 50, 50)
            pygame.draw.rect(screen, color, rect)
            pygame.draw.rect(screen, (150, 150, 150), rect, 2)
            
            text_surf = small_font.render(text, True, text_color if active else (100, 100, 100))
            text_rect = text_surf.get_rect(center=rect.center)
            screen.blit(text_surf, text_rect)
        
        # Draw buttons
        draw_button(self.buttons['scramble'], 'Scramble', not self.solving)
        draw_button(self.buttons['solve'], 'Solve', not self.solving and not self.is_solved())
        draw_button(self.buttons['reset'], 'Reset')
        draw_button(self.buttons['pause'], 'Pause' if not self.paused else 'Resume', self.solving)
        draw_button(self.buttons['speed_up'], '+', True)
        draw_button(self.buttons['speed_down'], '-', True)
        draw_button(self.buttons['help'], '?', True)
        
        # Speed indicator
        speed_text = f"Speed: {self.animation_speed:.1f}x"
        speed_surf = small_font.render(speed_text, True, (255, 255, 255))
        screen.blit(speed_surf, (580, SCREEN_HEIGHT - 75))
        
        # Status information
        y_offset = 20
        
        if self.scramble:
            scramble_text = f"Scramble: {self.scramble}"
            if len(scramble_text) > 80:
                scramble_text = scramble_text[:77] + "..."
            text_surf = small_font.render(scramble_text, True, (200, 200, 200))
            screen.blit(text_surf, (20, y_offset))
            y_offset += 25
        
        if self.solving:
            progress = f"Move {self.current_move_index + 1}/{len(self.solution_moves)}"
            if self.current_move_index < len(self.solution_moves):
                current_move = self.solution_moves[self.current_move_index]
                progress += f" - Current: {current_move}"
            
            text_surf = small_font.render(progress, True, (100, 200, 100))
            screen.blit(text_surf, (20, y_offset))
            y_offset += 25
            
            # Show move description
            if self.current_move_index < len(self.solution_moves):
                current_move = self.solution_moves[self.current_move_index]
                description = self.get_move_description(current_move)
                desc_surf = small_font.render(f"📖 {description}", True, (150, 150, 255))
                screen.blit(desc_surf, (20, y_offset))
                y_offset += 25
            
            if self.paused:
                pause_surf = font.render("PAUSED", True, (255, 200, 0))
                screen.blit(pause_surf, (20, y_offset))
        
        elif self.is_solved():
            solved_surf = font.render("SOLVED! 🎉", True, (0, 255, 0))
            screen.blit(solved_surf, (20, y_offset))
        
        # Draw help overlay
        if self.show_help:
            self.draw_help_overlay()
    
    def draw_help_overlay(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(200)
        overlay.fill((0, 0, 0))
        screen.blit(overlay, (0, 0))
        
        help_text = [
            "RUBIK'S CUBE SOLVER - CONTROLS",
            "",
            "MOUSE CONTROLS:",
            "• Click 'Scramble' to generate random scramble",
            "• Click 'Solve' to start solving animation",
            "• Click 'Reset' to return to solved state",
            "• Click 'Pause/Resume' during solving",
            "• Click '+/-' to adjust animation speed",
            "",
            "KEYBOARD CONTROLS:",
            "• SPACE - Scramble cube",
            "• ENTER - Start solving",
            "• R - Reset cube",
            "• P - Pause/Resume solving",
            "• UP/DOWN - Adjust speed",
            "• 1-9 - Set scramble length (10-90 moves)",
            "• ESC or H - Toggle this help",
            "",
            "MOVE NOTATION:",
            "• U/D = Up/Down face • L/R = Left/Right face",
            "• F/B = Front/Back face • ' = Counter-clockwise",
            "• 2 = 180 degree turn",
            "",
            "Press ESC or H to close help"
        ]
        
        start_y = 80
        for i, line in enumerate(help_text):
            if line.startswith("RUBIK'S"):
                color = (255, 255, 0)
                text_surf = font.render(line, True, color)
            elif line.startswith(("MOUSE", "KEYBOARD", "MOVE")):
                color = (0, 255, 255)
                text_surf = small_font.render(line, True, color)
            elif line.startswith("•"):
                color = (200, 200, 200)
                text_surf = small_font.render(line, True, color)
            else:
                color = (255, 255, 255)
                text_surf = small_font.render(line, True, color)
            
            text_rect = text_surf.get_rect(center=(SCREEN_WIDTH // 2, start_y + i * 18))
            screen.blit(text_surf, text_rect)
    
    def cube_to_string(self):
        face_center_letters = {}
        for face in FACE_ORDER:
            center = self.cube.get_face(face)[1][1]
            face_center_letters[str(center)] = face
        
        face_string = ''
        for face in FACE_ORDER:
            face_matrix = self.cube.get_face(face)
            for row in face_matrix:
                for sticker in row:
                    sticker_str = str(sticker)
                    face_letter = face_center_letters.get(sticker_str, 'X')
                    face_string += face_letter
        return face_string
    
    def is_solved(self):
        try:
            for face in FACE_ORDER:
                matrix = self.cube.get_face(face)
                center = matrix[1][1]
                for row in matrix:
                    for sticker in row:
                        if str(sticker) != str(center):
                            return False
            return True
        except:
            return False
    
    def scramble_cube(self):
        if not self.solving:
            self.scramble = self.generate_scramble()
            scramble_moves = self.scramble.split()
            
            # Print scramble with descriptions
            print(f"🌀 Scramble ({len(scramble_moves)} moves): {self.scramble}")
            print("📖 Move descriptions:")
            for i, move in enumerate(scramble_moves[:5]):  # Show first 5 moves
                print(f"   {i+1}. {move}: {self.get_move_description(move)}")
            if len(scramble_moves) > 5:
                print(f"   ... and {len(scramble_moves) - 5} more moves")
            
            self.cube = pc.Cube()  # Reset to solved
            self.cube(self.scramble)
    
    def solve_cube(self):
        if self.solving or self.is_solved():
            return
        
        cube_str = self.cube_to_string()
        print("Facelet String:", cube_str)
        
        try:
            self.solution = solve(cube_str)
            self.solution_moves = self.solution.split()
            
            print(f"✅ Solution ({len(self.solution_moves)} moves): {self.solution}")
            
            # Print solution with descriptions
            print("📖 Solution breakdown (first 10 moves):")
            for i, move in enumerate(self.solution_moves[:10]):
                print(f"   {i+1}. {move}: {self.get_move_description(move)}")
            if len(self.solution_moves) > 10:
                print(f"   ... and {len(self.solution_moves) - 10} more moves")
            
            self.solving = True
            self.current_move_index = 0
            self.last_animation_time = time.time()
            
        except Exception as e:
            print("❌ Solver error:", e)
    
    def reset_cube(self):
        self.cube = pc.Cube()
        self.solving = False
        self.paused = False
        self.current_move_index = 0
        self.solution_moves = []
        self.scramble = ""
        print("🔄 Cube reset to solved state")
    
    def toggle_pause(self):
        if self.solving:
            self.paused = not self.paused
            print("⏸️ Paused" if self.paused else "▶️ Resumed")
    
    def adjust_speed(self, delta):
        self.animation_speed = max(0.1, min(5.0, self.animation_speed + delta))
        print(f"🏃 Speed: {self.animation_speed:.1f}x")
    
    def update_solving_animation(self):
        if not self.solving or self.paused or self.current_move_index >= len(self.solution_moves):
            return
        
        current_time = time.time()
        if current_time - self.last_animation_time >= (0.6 / self.animation_speed):
            move = self.solution_moves[self.current_move_index]
            
            # Enhanced logging with descriptions
            move_desc = self.get_move_description(move)
            print(f"🔄 Move {self.current_move_index + 1}/{len(self.solution_moves)}: {move} ({move_desc})")
            
            self.cube(move)
            self.current_move_index += 1
            self.last_animation_time = current_time
            
            if self.current_move_index >= len(self.solution_moves):
                self.solving = False
                print("🎉 Solving complete!")
    
    def handle_click(self, pos):
        if self.show_help:
            self.show_help = False
            return
        
        for button_name, rect in self.buttons.items():
            if rect.collidepoint(pos):
                if button_name == 'scramble' and not self.solving:
                    self.scramble_cube()
                elif button_name == 'solve' and not self.solving and not self.is_solved():
                    self.solve_cube()
                elif button_name == 'reset':
                    self.reset_cube()
                elif button_name == 'pause' and self.solving:
                    self.toggle_pause()
                elif button_name == 'speed_up':
                    self.adjust_speed(0.2)
                elif button_name == 'speed_down':
                    self.adjust_speed(-0.2)
                elif button_name == 'help':
                    self.show_help = True
                break
    
    def handle_keypress(self, key):
        if key == pygame.K_ESCAPE or key == pygame.K_h:
            self.show_help = not self.show_help
        elif not self.show_help:
            if key == pygame.K_SPACE and not self.solving:
                self.scramble_cube()
            elif key == pygame.K_RETURN and not self.solving and not self.is_solved():
                self.solve_cube()
            elif key == pygame.K_r:
                self.reset_cube()
            elif key == pygame.K_p and self.solving:
                self.toggle_pause()
            elif key == pygame.K_UP:
                self.adjust_speed(0.2)
            elif key == pygame.K_DOWN:
                self.adjust_speed(-0.2)
            elif pygame.K_1 <= key <= pygame.K_9:
                self.scramble_length = (key - pygame.K_0) * 10
                print(f"🎲 Scramble length set to {self.scramble_length}")
    
    def run(self):
        clock = pygame.time.Clock()
        print("🎮 Enhanced Rubik's Cube Solver Started!")
        print("💡 Press H for help and controls")
        print("📖 Move descriptions are always shown")
        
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
            self.draw_ui()
            
            pygame.display.flip()
            clock.tick(60)
        
        pygame.quit()
        print("👋 Thanks for using the Enhanced Rubik's Cube Solver!")

def main():
    visualizer = CubeVisualizer()
    visualizer.run()

if __name__ == "__main__":
    main()