from MazeGenerator import MazeGenerator
from MazeGenerator import CircularMazeGenerator
from MazeGenerator import ShapedMazeGenerator
import random
import string
from PIL import Image, ImageDraw, ImageFont
import os

# 1. Generate Regular Rectangular Maze
def generateRectangularMaze():
    print("1. Generating rectangular maze...")
    maze = MazeGenerator(width=20, height=28, cell_size=120,end_point=False)
    maze.generate()
    maze.save_image('out/maze_01.png', show_solution=False)
    maze.save_image('out/maze_01_solution.png', show_solution=True)
    print("   ✓ Rectangular maze puzzle saved")
    print("   ✓ Rectangular maze solution saved")

# 1B. Generate Circular Maze (with solutions)
def generateCircularMaze():
    print("\n1B. Generating circular maze...")
    circular = CircularMazeGenerator(rings=8, sectors=12, cell_size=35)
    circular.generate()
    circular.save_image('out/maze_circular.png', show_solution=False)
    circular.save_image('out/maze_circular_solution.png', show_solution=True)
    print("   ✓ Circular maze saved")
    print("   ✓ Circular maze solution saved")

# 1C. Generate Shaped Mazes (with solutions)
def generateShapedMaze():
    print("\n1C. Generating shaped mazes...")
    
    shapes = ['heart', 'star', 'circle', 'diamond', 'oval', 'triangle', 'hexagon']
    for shape in shapes:
        shaped = ShapedMazeGenerator(shape=shape, size=25, cell_size=30)
        shaped.generate()
        shaped.save_image(f'out/maze_{shape}.png', show_solution=False)
        shaped.save_image(f'out/maze_{shape}_solution.png', show_solution=True)
        print(f"   ✓ {shape.capitalize()}-shaped maze saved")
        print(f"   ✓ {shape.capitalize()}-shaped maze solution saved")

if __name__ == "__main__":
    generateRectangularMaze()
    generateCircularMaze()
    generateShapedMaze()
