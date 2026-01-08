from PIL import Image, ImageDraw
import numpy as np
from collections import deque
from add_outline import add_outline_to_maze
from create_folder import create_folder_if_not_exists
import random
import os
import argparse

class MazeFromOutline:
    def __init__(self, image_path, threshold=128, cell_size=10):
        # Initialize maze generator from image outline
        #
        # Args:
        #     image_path: Path to the outline image file
        #     threshold: Pixel brightness threshold (0-255)
        #     cell_size: Size of each maze cell in pixels
        self.image_path = image_path
        self.threshold = threshold
        self.cell_size = cell_size
        self.outline_array = None
        self.maze_walls = None
        self.width = 0
        self.height = 0
        self.grid_width = 0
        self.grid_height = 0
        self.inside_cells = []
        
    def load_outline(self):
        # Load and process the outline image
        
        # Open image and convert to grayscale
        img = Image.open(self.image_path).convert('L')
        
        # Convert to numpy array
        img_array = np.array(img)
        
        # Store dimensions
        self.height, self.width = img_array.shape
        
        # Create binary mask: True = boundary (black), False = inside (white)
        self.outline_array = img_array < self.threshold
        
        # Calculate grid dimensions
        self.grid_width = self.width // self.cell_size
        self.grid_height = self.height // self.cell_size
        
        # Find all cells that are inside the outline
        self.inside_cells = []
        for gy in range(self.grid_height):
            for gx in range(self.grid_width):
                # Check if center of cell is inside outline
                cx = gx * self.cell_size + self.cell_size // 2
                cy = gy * self.cell_size + self.cell_size // 2
                if cy < self.height and cx < self.width and not self.outline_array[cy, cx]:
                    self.inside_cells.append((gx, gy))
        
        print(f"Outline loaded: {self.width}x{self.height} pixels")
        print(f"Grid: {self.grid_width}x{self.grid_height} cells")
        print(f"Inside cells: {len(self.inside_cells)}")
        
        return self.outline_array
    
    def generate_maze(self):
        # Generate a maze within the outline using recursive backtracking
        
        if len(self.inside_cells) == 0:
            print("No inside cells found!")
            return
        
        # Initialize all walls as closed
        # maze_walls[y][x] = {'top': bool, 'right': bool, 'bottom': bool, 'left': bool, 'visited': bool}
        self.maze_walls = {}
        for gx, gy in self.inside_cells:
            self.maze_walls[(gx, gy)] = {
                'top': True, 'right': True, 'bottom': True, 'left': True, 'visited': False
            }
        
        # Start from random inside cell
        start_cell = random.choice(self.inside_cells)
        stack = [start_cell]
        self.maze_walls[start_cell]['visited'] = True
        
        while stack:
            current = stack[-1]
            gx, gy = current
            
            # Find unvisited neighbors that are inside the outline
            neighbors = []
            if (gx, gy-1) in self.maze_walls and not self.maze_walls[(gx, gy-1)]['visited']:
                neighbors.append(('top', gx, gy-1))
            if (gx+1, gy) in self.maze_walls and not self.maze_walls[(gx+1, gy)]['visited']:
                neighbors.append(('right', gx+1, gy))
            if (gx, gy+1) in self.maze_walls and not self.maze_walls[(gx, gy+1)]['visited']:
                neighbors.append(('bottom', gx, gy+1))
            if (gx-1, gy) in self.maze_walls and not self.maze_walls[(gx-1, gy)]['visited']:
                neighbors.append(('left', gx-1, gy))
            
            if neighbors:
                direction, nx, ny = random.choice(neighbors)
                
                # Remove walls between current and neighbor
                if direction == 'top':
                    self.maze_walls[(gx, gy)]['top'] = False
                    self.maze_walls[(nx, ny)]['bottom'] = False
                elif direction == 'right':
                    self.maze_walls[(gx, gy)]['right'] = False
                    self.maze_walls[(nx, ny)]['left'] = False
                elif direction == 'bottom':
                    self.maze_walls[(gx, gy)]['bottom'] = False
                    self.maze_walls[(nx, ny)]['top'] = False
                elif direction == 'left':
                    self.maze_walls[(gx, gy)]['left'] = False
                    self.maze_walls[(nx, ny)]['right'] = False
                
                self.maze_walls[(nx, ny)]['visited'] = True
                stack.append((nx, ny))
            else:
                stack.pop()
        
        print("Maze generated successfully!")
    
    def find_start_end_cells(self):
        # Find start cell on left border and end cell on right border
        if len(self.inside_cells) < 2:
            return None, None
        
        # Find leftmost cells (cells with smallest x coordinate)
        left_cells = []
        min_x = min(cell[0] for cell in self.inside_cells)
        for cell in self.inside_cells:
            if cell[0] == min_x:
                left_cells.append(cell)
        
        # Find rightmost cells (cells with largest x coordinate)
        right_cells = []
        max_x = max(cell[0] for cell in self.inside_cells)
        for cell in self.inside_cells:
            if cell[0] == max_x:
                right_cells.append(cell)
        
        # Pick random cell from left border as start
        start = random.choice(left_cells) if left_cells else None
        
        # Pick random cell from right border as end
        end = random.choice(right_cells) if right_cells else None
        
        return start, end
    
    def solve_maze(self, start_cell, end_cell):
        # Solve the maze using BFS
        #
        # Args:
        #     start_cell: (gx, gy) starting cell
        #     end_cell: (gx, gy) ending cell
        #
        # Returns:
        #     List of (gx, gy) cell coordinates representing the path
        
        queue = deque([(start_cell[0], start_cell[1], [start_cell])])
        visited = {start_cell}
        
        while queue:
            gx, gy, path = queue.popleft()
            
            # Check if we reached the end
            if (gx, gy) == end_cell:
                return path
            
            # Check all four directions
            cell = self.maze_walls.get((gx, gy))
            if not cell:
                continue
            
            # Up
            if not cell['top'] and (gx, gy-1) not in visited and (gx, gy-1) in self.maze_walls:
                visited.add((gx, gy-1))
                queue.append((gx, gy-1, path + [(gx, gy-1)]))
            
            # Right
            if not cell['right'] and (gx+1, gy) not in visited and (gx+1, gy) in self.maze_walls:
                visited.add((gx+1, gy))
                queue.append((gx+1, gy, path + [(gx+1, gy)]))
            
            # Down
            if not cell['bottom'] and (gx, gy+1) not in visited and (gx, gy+1) in self.maze_walls:
                visited.add((gx, gy+1))
                queue.append((gx, gy+1, path + [(gx, gy+1)]))
            
            # Left
            if not cell['left'] and (gx-1, gy) not in visited and (gx-1, gy) in self.maze_walls:
                visited.add((gx-1, gy))
                queue.append((gx-1, gy, path + [(gx-1, gy)]))
        
        return []  # No solution found
    
    def save_maze_without_solution(self, start_cell, end_cell, output_path='maze_no_solution.png', bg_color='white', outline_color='gray'):
        # Save the maze image without solution path
        #
        # Args:
        #     start_cell: (gx, gy) starting cell
        #     end_cell: (gx, gy) ending cell
        #     output_path: Where to save the output image
        #     bg_color: Background color (outside the car). Use 'white', 'transparent', or RGB tuple
        #     outline_color: Color for the car outline. Use color name or RGB tuple
        
        # Create new image with background color
        if bg_color == 'transparent':
            img = Image.new('RGBA', (self.width, self.height), (255, 255, 255, 0))
        else:
            img = Image.new('RGB', (self.width, self.height), bg_color)
        
        draw = ImageDraw.Draw(img)
        
        # Draw the original outline if outline_color is specified
        if outline_color:
            original_img = Image.open(self.image_path).convert('L')
            # Convert color name to RGB if needed
            if isinstance(outline_color, str):
                from PIL import ImageColor
                outline_rgb = ImageColor.getrgb(outline_color)
            else:
                outline_rgb = outline_color
            
            for y in range(self.height):
                for x in range(self.width):
                    if original_img.getpixel((x, y)) < self.threshold:
                        img.putpixel((x, y), outline_rgb)
        
        # Draw maze walls
        for (gx, gy), walls in self.maze_walls.items():
            x1 = gx * self.cell_size
            y1 = gy * self.cell_size
            x2 = x1 + self.cell_size
            y2 = y1 + self.cell_size
            
            if walls['top']:
                draw.line([(x1, y1), (x2, y1)], fill='black', width=2)
            if walls['right']:
                draw.line([(x2, y1), (x2, y2)], fill='black', width=2)
            if walls['bottom']:
                draw.line([(x1, y2), (x2, y2)], fill='black', width=2)
            if walls['left']:
                draw.line([(x1, y1), (x1, y2)], fill='black', width=2)
        
        # Mark start in red
        if start_cell:
            sx = start_cell[0] * self.cell_size + self.cell_size // 2
            sy = start_cell[1] * self.cell_size + self.cell_size // 2
            draw.ellipse([sx-5, sy-5, sx+5, sy+5], fill='red', outline='darkred')
        
        # Mark end in green
        if end_cell:
            ex = end_cell[0] * self.cell_size + self.cell_size // 2
            ey = end_cell[1] * self.cell_size + self.cell_size // 2
            draw.ellipse([ex-5, ey-5, ex+5, ey+5], fill='green', outline='darkgreen')
        
        img.save(output_path)
        print(f"Maze without solution saved to {output_path}")
        return img
    
    def save_maze_with_solution(self, start_cell, end_cell, solution_path, output_path='maze_solution.png', bg_color='white', outline_color='gray'):
        # Save the maze image with solution path
        #
        # Args:
        #     start_cell: (gx, gy) starting cell
        #     end_cell: (gx, gy) ending cell
        #     solution_path: List of (gx, gy) cells in the solution
        #     output_path: Where to save the output image
        #     bg_color: Background color (outside the car). Use 'white', 'transparent', or RGB tuple
        #     outline_color: Color for the car outline. Use color name or RGB tuple
        
        # Create new image with background color
        if bg_color == 'transparent':
            img = Image.new('RGBA', (self.width, self.height), (255, 255, 255, 0))
        else:
            img = Image.new('RGB', (self.width, self.height), bg_color)
        
        draw = ImageDraw.Draw(img)
        
        # Draw the original outline if outline_color is specified
        if outline_color:
            original_img = Image.open(self.image_path).convert('L')
            # Convert color name to RGB if needed
            if isinstance(outline_color, str):
                from PIL import ImageColor
                outline_rgb = ImageColor.getrgb(outline_color)
            else:
                outline_rgb = outline_color
            
            for y in range(self.height):
                for x in range(self.width):
                    if original_img.getpixel((x, y)) < self.threshold:
                        img.putpixel((x, y), outline_rgb)
        
        # Draw maze walls
        for (gx, gy), walls in self.maze_walls.items():
            x1 = gx * self.cell_size
            y1 = gy * self.cell_size
            x2 = x1 + self.cell_size
            y2 = y1 + self.cell_size
            
            if walls['top']:
                draw.line([(x1, y1), (x2, y1)], fill='gray', width=2)
            if walls['right']:
                draw.line([(x2, y1), (x2, y2)], fill='gray', width=2)
            if walls['bottom']:
                draw.line([(x1, y2), (x2, y2)], fill='gray', width=2)
            if walls['left']:
                draw.line([(x1, y1), (x1, y2)], fill='gray', width=2)
        
        # Draw solution path in red
        if len(solution_path) > 1:
            for i in range(len(solution_path) - 1):
                gx1, gy1 = solution_path[i]
                gx2, gy2 = solution_path[i + 1]
                
                cx1 = gx1 * self.cell_size + self.cell_size // 2
                cy1 = gy1 * self.cell_size + self.cell_size // 2
                cx2 = gx2 * self.cell_size + self.cell_size // 2
                cy2 = gy2 * self.cell_size + self.cell_size // 2
                
                draw.line([(cx1, cy1), (cx2, cy2)], fill='black', width=8)
        
        # Mark start in red
        if start_cell:
            sx = start_cell[0] * self.cell_size + self.cell_size // 2
            sy = start_cell[1] * self.cell_size + self.cell_size // 2
            draw.ellipse([sx-5, sy-5, sx+5, sy+5], fill='red', outline='darkred')
        
        # Mark end in green
        if end_cell:
            ex = end_cell[0] * self.cell_size + self.cell_size // 2
            ey = end_cell[1] * self.cell_size + self.cell_size // 2
            draw.ellipse([ex-5, ey-5, ex+5, ey+5], fill='blue', outline='darkgreen')
        
        img.save(output_path)
        print(f"Maze with solution saved to {output_path}")
        return img


# Example usage
if __name__ == "__main__":

    parser = argparse.ArgumentParser()
    # optional positional with default
    parser.add_argument('input_file', nargs='?', default='car_image2.png', help="Path to input image")  

    # new optional flags with defaults and types
    parser.add_argument('-t','--threshold', type=int, default=128, help="Binarization threshold (default: 128)") 
    parser.add_argument('-c','--cell-size', type=int, default=70, help="Cell size in pixels (default: 70)")      

    args = parser.parse_args()
    print(args.input_file, args.threshold, args.cell_size)

#    parser = argparse.ArgumentParser()
#    parser.add_argument('input_file', default='car_image2.png', nargs='?')

    # Create maze generator from outline image
    # cell_size controls how fine the maze is (smaller = more complex)
    
    input_file = parser.parse_args().input_file
    threshold = parser.parse_args().threshold
    cell_size = parser.parse_args().cell_size
    
    maze = MazeFromOutline(input_file, threshold=threshold, cell_size=cell_size)

    output_file = os.path.splitext(os.path.basename(input_file))[0]

    folder_name = output_file+'_output'
    create_folder_if_not_exists(folder_name)
    
    # Load the outline
    maze.load_outline()
    
    # Generate maze within the outline
    print("\nGenerating maze...")
    maze.generate_maze()
    
    # Find start and end points
    start_cell, end_cell = maze.find_start_end_cells()
    print(f"\nStart cell: {start_cell}")
    print(f"End cell: {end_cell}")
    
    if start_cell and end_cell:
        # Save maze without solution
        # Options for background:
        # bg_color='white' - white background
        # bg_color='transparent' - transparent background (saves as PNG)
        # bg_color=(255, 200, 200) - custom RGB color (light red example)
        # outline_color='gray' - gray car outline
        # outline_color=(100, 100, 100) - custom RGB
        # outline_color=None - no outline drawn
        maze.save_maze_without_solution(start_cell, end_cell, os.path.join(folder_name,output_file + '_puzzle_raw.png'), 
                                        bg_color='white', outline_color='black')
        
        add_outline_to_maze(os.path.join(folder_name,output_file + '_puzzle_raw.png'),input_file,os.path.join(folder_name,output_file + '_puzzle.png'))

    #    add_outline_to_maze(
    #        input_path='car_image1_solved_raw.png',
    #        mask_path='car_image1.png',
    #        output_path='car_image1_solved.png',
    #        outline_thickness=8
    #    )
        
        # Solve the maze
        print("\nSolving maze...")
        solution = maze.solve_maze(start_cell, end_cell)
        
        if solution:
            print(f"Solution found! Path length: {len(solution)} cells")
            
            # Save maze with solution
            maze.save_maze_with_solution(start_cell, end_cell, solution, os.path.join(folder_name, output_file + '_solved_raw.png'),
                                        bg_color='white', outline_color='gray')
            add_outline_to_maze(os.path.join(folder_name, output_file + '_solved_raw.png'),input_file,os.path.join(folder_name, output_file + '_solved.png'))
        else:
            print("No solution found!")
    else:
        print("Could not find start or end cells!")