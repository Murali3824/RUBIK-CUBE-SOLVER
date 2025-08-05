import pygame
from cube_visualizer import CubeVisualizer

def main():
    pygame.init()
    visualizer = CubeVisualizer()
    visualizer.run()

if __name__ == "__main__":
    main()