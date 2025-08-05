import pygame
from constants import SCREEN_WIDTH, SCREEN_HEIGHT
from cube_utils import is_solved, get_move_description

def create_buttons():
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

def draw_ui(visualizer):
    small_font = pygame.font.Font(None, 18)
    font = pygame.font.Font(None, 24)
    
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
        pygame.draw.rect(visualizer.screen, color, rect)
        pygame.draw.rect(visualizer.screen, (150, 150, 150), rect, 2)
        
        text_surf = small_font.render(text, True, text_color if active else (100, 100, 100))
        text_rect = text_surf.get_rect(center=rect.center)
        visualizer.screen.blit(text_surf, text_rect)
    
    # Draw buttons
    draw_button(visualizer.buttons['scramble'], 'Scramble', not visualizer.solving)
    draw_button(visualizer.buttons['solve'], 'Solve', not visualizer.solving and not is_solved(visualizer.cube))
    draw_button(visualizer.buttons['reset'], 'Reset')
    draw_button(visualizer.buttons['pause'], 'Pause' if not visualizer.paused else 'Resume', visualizer.solving)
    draw_button(visualizer.buttons['speed_up'], '+', True)
    draw_button(visualizer.buttons['speed_down'], '-', True)
    draw_button(visualizer.buttons['help'], '?', True)
    
    # Speed indicator
    speed_text = f"Speed: {visualizer.animation_speed:.1f}x"
    speed_surf = small_font.render(speed_text, True, (255, 255, 255))
    visualizer.screen.blit(speed_surf, (580, SCREEN_HEIGHT - 75))
    
    # Status information
    y_offset = 20
    
    if visualizer.scramble:
        scramble_text = f"Scramble: {visualizer.scramble}"
        if len(scramble_text) > 80:
            scramble_text = scramble_text[:77] + "..."
        text_surf = small_font.render(scramble_text, True, (200, 200, 200))
        visualizer.screen.blit(text_surf, (20, y_offset))
        y_offset += 25
    
    if visualizer.solving:
        progress = f"Move {visualizer.current_move_index + 1}/{len(visualizer.solution_moves)}"
        if visualizer.current_move_index < len(visualizer.solution_moves):
            current_move = visualizer.solution_moves[visualizer.current_move_index]
            progress += f" - Current: {current_move}"
        
        text_surf = small_font.render(progress, True, (100, 200, 100))
        visualizer.screen.blit(text_surf, (20, y_offset))
        y_offset += 25
        
        # Show move description
        if visualizer.current_move_index < len(visualizer.solution_moves):
            current_move = visualizer.solution_moves[visualizer.current_move_index]
            description = get_move_description(current_move)
            desc_surf = small_font.render(f" {description}", True, (150, 150, 255))
            visualizer.screen.blit(desc_surf, (20, y_offset))
            y_offset += 25
        
        if visualizer.paused:
            pause_surf = font.render("PAUSED", True, (255, 200, 0))
            visualizer.screen.blit(pause_surf, (20, y_offset))
    
    elif is_solved(visualizer.cube):
        solved_surf = font.render("SOLVED! ", True, (0, 255, 0))
        visualizer.screen.blit(solved_surf, (20, y_offset))
    
    # Draw help overlay
    if visualizer.show_help:
        # print("DEBUG: Drawing help overlay")  # Debug print
        draw_help_overlay(visualizer)

def draw_help_overlay(visualizer):
    overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
    overlay.set_alpha(220)  # Increased alpha for better visibility
    overlay.fill((0, 0, 0))
    visualizer.screen.blit(overlay, (0, 0))
    
    small_font = pygame.font.Font(None, 18)
    font = pygame.font.Font(None, 24)
    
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
        visualizer.screen.blit(text_surf, text_rect)