import random
import string
from PIL import Image, ImageDraw, ImageFont
import os

# ============================================
# 1. MAZE GENERATOR (RECTANGULAR)
# ============================================
class MazeGenerator:
    def __init__(self, width=15, height=15, cell_size=40, end_point=True):
        self.width = width
        self.height = height
        self.cell_size = cell_size
        self.end_point = end_point
        # Calculate starting position (left middle)
        self.start_x = 0
        self.start_y = height // 2
        # Calculate ending position (right middle)
        self.end_x = width - 1
        self.end_y = height // 2
        self.maze = [[{'top': True, 'right': True, 'bottom': True, 'left': True, 'visited': False} 
                    for _ in range(width)] for _ in range(height)]
    def generate(self):
        """Generate maze using recursive backtracking algorithm"""
        # Start from left middle instead of (0,0)
        stack = [(self.start_x, self.start_y)]
        self.maze[self.start_y][self.start_x]['visited'] = True
        
        # Rest of the method stays the same...
#class MazeGenerator:
#    def __init__(self, width=15, height=15, cell_size=40, end_point=True):
#        self.width = width
#        self.height = height
###        self.cell_size = cell_size
#        self.end_point = end_point
#        self.maze = [[{'top': True, 'right': True, 'bottom': True, 'left': True, 'visited': False} 
#                      for _ in range(width)] for _ in range(height)]
#        
#    def generate(self):
#        """Generate maze using recursive backtracking algorithm"""
#        stack = [(0, 0)]
#        self.maze[0][0]['visited'] = True
        
        while stack:
            current = stack[-1]
            x, y = current
            
            # Find unvisited neighbors
            neighbors = []
            if y > 0 and not self.maze[y-1][x]['visited']:
                neighbors.append(('top', x, y-1))
            if x < self.width-1 and not self.maze[y][x+1]['visited']:
                neighbors.append(('right', x+1, y))
            if y < self.height-1 and not self.maze[y+1][x]['visited']:
                neighbors.append(('bottom', x, y+1))
            if x > 0 and not self.maze[y][x-1]['visited']:
                neighbors.append(('left', x-1, y))
            
            if neighbors:
                direction, nx, ny = random.choice(neighbors)
                
                # Remove walls
                if direction == 'top':
                    self.maze[y][x]['top'] = False
                    self.maze[ny][nx]['bottom'] = False
                elif direction == 'right':
                    self.maze[y][x]['right'] = False
                    self.maze[ny][nx]['left'] = False
                elif direction == 'bottom':
                    self.maze[y][x]['bottom'] = False
                    self.maze[ny][nx]['top'] = False
                elif direction == 'left':
                    self.maze[y][x]['left'] = False
                    self.maze[ny][nx]['right'] = False
                
                self.maze[ny][nx]['visited'] = True
                stack.append((nx, ny))
            else:
                stack.pop()

    def solve(self):
        """Solve the maze using BFS and return the path"""
        from collections import deque
        
        # Start from left middle
        queue = deque([(self.start_x, self.start_y, [(self.start_x, self.start_y)])])
        visited = {(self.start_x, self.start_y)}
        
        # Rest stays the same...    
#    def solve(self):
#        """Solve the maze using BFS and return the path"""
#        from collections import deque
#        
        # BFS to find shortest path
#        queue = deque([(0, 0, [(0, 0)])])
#        visited = {(0, 0)}
        
        while queue:
            x, y, path = queue.popleft()
            
            # Check if we reached the end (right middle)
            if x == self.end_x and y == self.end_y:
                return path
    
#        while queue:
#            x, y, path = queue.popleft()
#            
            # Check if we reached the end
#            if x == self.width - 1 and y == self.height - 1:
#                return path
            
            # Check all four directions
            cell = self.maze[y][x]
            
            # Up
            if not cell['top'] and (x, y-1) not in visited and y > 0:
                visited.add((x, y-1))
                queue.append((x, y-1, path + [(x, y-1)]))
            
            # Right
            if not cell['right'] and (x+1, y) not in visited and x < self.width - 1:
                visited.add((x+1, y))
                queue.append((x+1, y, path + [(x+1, y)]))
            
            # Down
            if not cell['bottom'] and (x, y+1) not in visited and y < self.height - 1:
                visited.add((x, y+1))
                queue.append((x, y+1, path + [(x, y+1)]))
            
            # Left
            if not cell['left'] and (x-1, y) not in visited and x > 0:
                visited.add((x-1, y))
                queue.append((x-1, y, path + [(x-1, y)]))
        
        return []  # No solution found
    
    def save_image(self, filename='maze.png', show_solution=False):
        """Save maze as PNG image"""
        img_width = self.width * self.cell_size + 1
        img_height = self.height * self.cell_size + 1
        
        img = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(img)
        
        # Draw solution path if requested
        if show_solution:
            solution_path = self.solve()
            if solution_path:
                # Draw path line
                for i in range(len(solution_path) - 1):
                    x1, y1 = solution_path[i]
                    x2, y2 = solution_path[i + 1]
                    
                    cx1 = x1 * self.cell_size + self.cell_size // 2
                    cy1 = y1 * self.cell_size + self.cell_size // 2
                    cx2 = x2 * self.cell_size + self.cell_size // 2
                    cy2 = y2 * self.cell_size + self.cell_size // 2
                    
#                    draw.line([(cx1, cy1), (cx2, cy2)], fill='red', width=5)
                    draw.line([(cx1, cy1), (cx2, cy2)], fill='black', width=8)
        
        # Draw maze walls
        if show_solution:
            fillcolr = 'gray'
        else:
            fillcolr = 'black'
        
        for y in range(self.height):
            for x in range(self.width):
                cell = self.maze[y][x]
                x1 = x * self.cell_size
                y1 = y * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                
                if cell['top']:
                    draw.line([(x1, y1), (x2, y1)], fill=fillcolr, width=3)
                if cell['right']:
                    draw.line([(x2, y1), (x2, y2)], fill=fillcolr, width=3)
                if cell['bottom']:
                    draw.line([(x1, y2), (x2, y2)], fill=fillcolr, width=3)
                if cell['left']:
                    draw.line([(x1, y1), (x1, y2)], fill=fillcolr, width=3)
                
#                if cell['top']:
#                    draw.line([(x1, y1), (x2, y1)], fill='black', width=3)
#                if cell['right']:
#                    draw.line([(x2, y1), (x2, y2)], fill='black', width=3)
#                if cell['bottom']:
#                    draw.line([(x1, y2), (x2, y2)], fill='black', width=3)
#                if cell['left']:
#                    draw.line([(x1, y1), (x1, y2)], fill='black', width=3)

        if self.end_point:
            # Draw START marker at left middle
            start_x = self.start_x * self.cell_size + self.cell_size // 2
            start_y = self.start_y * self.cell_size + self.cell_size // 2
            
            # Rest of the START marker code stays the same...

#        if self.end_point:
            # Draw START marker
#            start_x = self.cell_size // 2
#            start_y = self.cell_size // 2
            
            try:
                # Load the icon image
                start_icon = Image.open('start_icon.png')  # Replace with your image file path
                
                # Resize the icon to fit (30x30 pixels to match the circle size)
                icon_size = (int(self.cell_size*.8), int(self.cell_size*.8))
                start_icon = start_icon.resize(icon_size, Image.Resampling.LANCZOS)
                
                # Calculate position to center the icon
                icon_x = start_x - icon_size[0] // 2
                icon_y = start_y - icon_size[1] // 2
                
                # Paste the icon onto the image
                # If your icon has transparency, use the fourth parameter
                if start_icon.mode == 'RGBA':
                    img.paste(start_icon, (icon_x, icon_y), start_icon)
                else:
                    img.paste(start_icon, (icon_x, icon_y))
                    
            except FileNotFoundError:
                # Fallback to circle if image not found
                draw.ellipse([start_x-15, start_y-15, start_x+15, start_y+15], 
                             fill='gray', outline='darkgray', width=2)
    

            # Draw FINISH marker using an image (right middle)
            finish_x = self.end_x * self.cell_size + self.cell_size // 2
            finish_y = self.end_y * self.cell_size + self.cell_size // 2

            try:
                # Load the icon image
                finish_icon = Image.open('finish_icon.png')
                # ... rest of the finish icon code stays the same           
            # Draw FINISH marker using an image
#            finish_x = (self.width - 1) * self.cell_size + self.cell_size // 2
#            finish_y = (self.height - 1) * self.cell_size + self.cell_size // 2
            
#            try:
                # Load the icon image
#                finish_icon = Image.open('finish_icon.png')  # Replace with your image file path
                
                # Resize the icon to fit (30x30 pixels to match the circle size)
                icon_size = (int(self.cell_size*.8), int(self.cell_size*.8))
                finish_icon = finish_icon.resize(icon_size, Image.Resampling.LANCZOS)
                
                # Calculate position to center the icon
                icon_x = finish_x - icon_size[0] // 2
                icon_y = finish_y - icon_size[1] // 2
                
                # Paste the icon onto the image
                # If your icon has transparency, use the fourth parameter
                if finish_icon.mode == 'RGBA':
                    img.paste(finish_icon, (icon_x, icon_y), finish_icon)
                else:
                    img.paste(finish_icon, (icon_x, icon_y))
                    
            except FileNotFoundError:
                # Fallback to circle if image not found
                draw.ellipse([finish_x-15, finish_y-15, finish_x+15, finish_y+15], 
                             fill='green', outline='darkgreen', width=2)
                    
        # Draw FINISH marker
    #        finish_x = (self.width - 1) * self.cell_size + self.cell_size // 2
    #        finish_y = (self.height - 1) * self.cell_size + self.cell_size // 2
    #        draw.ellipse([finish_x-15, finish_y-15, finish_x+15, finish_y+15], 
    #                     fill='blue', outline='darkblue', width=2)
        
        img.save(filename)
        print(f"Maze saved as {filename}")

# ============================================
# 1B. CIRCULAR MAZE GENERATOR
# ============================================

class CircularMazeGenerator:
    def __init__(self, rings=8, sectors=12, cell_size=40):
        self.rings = rings
        self.sectors = sectors
        self.cell_size = cell_size
        self.maze = []
        
        # Initialize circular maze structure
        for ring in range(rings):
            ring_cells = []
            num_cells = sectors * (ring + 1)  # More cells in outer rings
            for cell in range(num_cells):
                ring_cells.append({
                    'inner': True,  # Wall to inner ring
                    'outer': True,  # Wall to outer ring
                    'cw': True,     # Clockwise wall
                    'ccw': True,    # Counter-clockwise wall
                    'visited': False
                })
            self.maze.append(ring_cells)
    
    def generate(self):
        """Generate circular maze"""
        import math
        stack = [(0, 0)]  # Start at center
        self.maze[0][0]['visited'] = True
        
        while stack:
            ring, cell = stack[-1]
            current_cells = len(self.maze[ring])
            
            neighbors = []
            
            # Inner neighbor
            if ring > 0:
                inner_cells = len(self.maze[ring-1])
                inner_cell = int(cell * inner_cells / current_cells)
                if not self.maze[ring-1][inner_cell]['visited']:
                    neighbors.append(('inner', ring-1, inner_cell))
            
            # Outer neighbor
            if ring < self.rings - 1:
                outer_cells = len(self.maze[ring+1])
                outer_cell = int(cell * outer_cells / current_cells)
                if not self.maze[ring+1][outer_cell]['visited']:
                    neighbors.append(('outer', ring+1, outer_cell))
            
            # Clockwise neighbor
            next_cell = (cell + 1) % current_cells
            if not self.maze[ring][next_cell]['visited']:
                neighbors.append(('cw', ring, next_cell))
            
            # Counter-clockwise neighbor
            prev_cell = (cell - 1) % current_cells
            if not self.maze[ring][prev_cell]['visited']:
                neighbors.append(('ccw', ring, prev_cell))
            
            if neighbors:
                direction, new_ring, new_cell = random.choice(neighbors)
                
                # Remove walls
                if direction == 'inner':
                    self.maze[ring][cell]['inner'] = False
                    self.maze[new_ring][new_cell]['outer'] = False
                elif direction == 'outer':
                    self.maze[ring][cell]['outer'] = False
                    self.maze[new_ring][new_cell]['inner'] = False
                elif direction == 'cw':
                    self.maze[ring][cell]['cw'] = False
                    self.maze[new_ring][new_cell]['ccw'] = False
                elif direction == 'ccw':
                    self.maze[ring][cell]['ccw'] = False
                    self.maze[new_ring][new_cell]['cw'] = False
                
                self.maze[new_ring][new_cell]['visited'] = True
                stack.append((new_ring, new_cell))
            else:
                stack.pop()
    
    def solve(self):
        """Solve the circular maze using BFS"""
        from collections import deque
        
        # Start at center (ring 0, cell 0)
        start = (0, 0)
        # End at outermost ring
        end_ring = self.rings - 1
        end_cell = 0  # First cell of outer ring
        
        queue = deque([(start[0], start[1], [start])])
        visited = {start}
        
        while queue:
            ring, cell, path = queue.popleft()
            
            # Check if we reached the end
            if ring == end_ring:
                return path
            
            current_cells = len(self.maze[ring])
            
            # Check inner neighbor
            if ring > 0 and not self.maze[ring][cell]['inner']:
                inner_cells = len(self.maze[ring-1])
                inner_cell = int(cell * inner_cells / current_cells)
                if (ring-1, inner_cell) not in visited:
                    visited.add((ring-1, inner_cell))
                    queue.append((ring-1, inner_cell, path + [(ring-1, inner_cell)]))
            
            # Check outer neighbor
            if ring < self.rings - 1 and not self.maze[ring][cell]['outer']:
                outer_cells = len(self.maze[ring+1])
                outer_cell = int(cell * outer_cells / current_cells)
                if (ring+1, outer_cell) not in visited:
                    visited.add((ring+1, outer_cell))
                    queue.append((ring+1, outer_cell, path + [(ring+1, outer_cell)]))
            
            # Check clockwise neighbor
            if not self.maze[ring][cell]['cw']:
                next_cell = (cell + 1) % current_cells
                if (ring, next_cell) not in visited:
                    visited.add((ring, next_cell))
                    queue.append((ring, next_cell, path + [(ring, next_cell)]))
            
            # Check counter-clockwise neighbor
            if not self.maze[ring][cell]['ccw']:
                prev_cell = (cell - 1) % current_cells
                if (ring, prev_cell) not in visited:
                    visited.add((ring, prev_cell))
                    queue.append((ring, prev_cell, path + [(ring, prev_cell)]))
        
        return []
    
    def save_image(self, filename='circular_maze.png', show_solution=False):
        """Save circular maze as PNG image"""
        import math
        
        img_size = (self.rings + 1) * self.cell_size * 2 + 100
        img = Image.new('RGB', (img_size, img_size), 'white')
        draw = ImageDraw.Draw(img)
        
        center_x = img_size // 2
        center_y = img_size // 2
        
        # Draw solution if requested
        if show_solution:
            solution = self.solve()
            if solution:
                for i in range(len(solution) - 1):
                    ring1, cell1 = solution[i]
                    ring2, cell2 = solution[i + 1]
                    
                    num_cells1 = len(self.maze[ring1])
                    angle1 = 2 * math.pi * cell1 / num_cells1 + math.pi / num_cells1
                    radius1 = (ring1 + 1.5) * self.cell_size
                    
                    num_cells2 = len(self.maze[ring2])
                    angle2 = 2 * math.pi * cell2 / num_cells2 + math.pi / num_cells2
                    radius2 = (ring2 + 1.5) * self.cell_size
                    
                    x1 = center_x + radius1 * math.cos(angle1)
                    y1 = center_y + radius1 * math.sin(angle1)
                    x2 = center_x + radius2 * math.cos(angle2)
                    y2 = center_y + radius2 * math.sin(angle2)
                    
                    draw.line([(x1, y1), (x2, y2)], fill='red', width=4)
        
        # Draw rings and radial lines
        for ring in range(self.rings + 1):
            radius = (ring + 1) * self.cell_size
            draw.ellipse([center_x - radius, center_y - radius, 
                         center_x + radius, center_y + radius], 
                        outline='black', width=2)
        
        # Draw radial walls
        for ring in range(self.rings):
            num_cells = len(self.maze[ring])
            radius_inner = (ring + 1) * self.cell_size
            radius_outer = (ring + 2) * self.cell_size
            
            for cell in range(num_cells):
                angle = 2 * math.pi * cell / num_cells
                
                # Draw clockwise wall if needed
                if self.maze[ring][cell]['cw']:
                    x1 = center_x + radius_inner * math.cos(angle)
                    y1 = center_y + radius_inner * math.sin(angle)
                    x2 = center_x + radius_outer * math.cos(angle)
                    y2 = center_y + radius_outer * math.sin(angle)
                    draw.line([(x1, y1), (x2, y2)], fill='black', width=2)
        
        # Draw START at center
        draw.ellipse([center_x-20, center_y-20, center_x+20, center_y+20], 
                    fill='green', outline='darkgreen', width=2)
        
        # Draw FINISH at outer edge
        finish_angle = 0
        finish_radius = self.rings * self.cell_size
        finish_x = center_x + finish_radius * math.cos(finish_angle)
        finish_y = center_y + finish_radius * math.sin(finish_angle)
        draw.ellipse([finish_x-20, finish_y-20, finish_x+20, finish_y+20], 
                    fill='red', outline='darkred', width=2)
        
        img.save(filename)
        print(f"Circular maze saved as {filename}")

# ============================================
# 1C. SHAPED MAZE GENERATOR (HEART, STAR, CAR, ETC)
# ============================================

class ShapedMazeGenerator:
    def __init__(self, shape='heart', size=20, cell_size=30):
        self.shape = shape
        self.size = size
        self.cell_size = cell_size
        self.grid_size = size
        self.maze = [[{'top': True, 'right': True, 'bottom': True, 'left': True, 
                       'visited': False, 'active': False} 
                      for _ in range(size)] for _ in range(size)]
        self._mark_shape()
        
    def _mark_shape(self):
        """Mark which cells are part of the shape"""
        import math
        center = self.grid_size // 2
        
        if self.shape == 'circle':
            radius = self.grid_size // 2 - 2
            for y in range(self.grid_size):
                for x in range(self.grid_size):
                    dist = math.sqrt((x - center)**2 + (y - center)**2)
                    if dist <= radius:
                        self.maze[y][x]['active'] = True
        
        elif self.shape == 'oval':
            # Ellipse shape
            a = self.grid_size // 2 - 2  # horizontal radius
            b = self.grid_size // 3  # vertical radius (smaller)
            for y in range(self.grid_size):
                for x in range(self.grid_size):
                    # Ellipse formula: (x-h)²/a² + (y-k)²/b² <= 1
                    dx = x - center
                    dy = y - center
                    if (dx**2 / a**2 + dy**2 / b**2) <= 1:
                        self.maze[y][x]['active'] = True
        
        elif self.shape == 'heart':
            for y in range(self.grid_size):
                for x in range(self.grid_size):
                    # Heart shape formula
                    px = (x - center) / (self.grid_size / 6)
                    py = (center - y) / (self.grid_size / 6)
                    if (px**2 + py**2 - 1)**3 - px**2 * py**3 <= 0:
                        self.maze[y][x]['active'] = True
        
        elif self.shape == 'star':
            for y in range(self.grid_size):
                for x in range(self.grid_size):
                    dx = x - center
                    dy = y - center
                    angle = math.atan2(dy, dx)
                    dist = math.sqrt(dx**2 + dy**2)
                    # 5-pointed star
                    star_radius = (self.grid_size / 3) * (1 + 0.5 * math.cos(5 * angle))
                    if dist <= star_radius:
                        self.maze[y][x]['active'] = True
        
        elif self.shape == 'triangle':
            # Equilateral triangle pointing up
            height = self.grid_size - 4
            for y in range(self.grid_size):
                for x in range(self.grid_size):
                    # Triangle from bottom
                    y_from_bottom = self.grid_size - y - 2
                    width_at_y = (y_from_bottom / height) * (self.grid_size - 4)
                    x_center = center
                    if y_from_bottom >= 0 and y_from_bottom <= height:
                        if abs(x - x_center) <= width_at_y / 2:
                            self.maze[y][x]['active'] = True
        
        elif self.shape == 'hexagon':
            # Regular hexagon
            radius = self.grid_size // 2 - 2
            for y in range(self.grid_size):
                for x in range(self.grid_size):
                    dx = abs(x - center)
                    dy = abs(y - center)
                    # Hexagon boundary check
                    if dx <= radius and dy <= radius * 0.866:  # 0.866 ≈ sqrt(3)/2
                        if dx * 0.866 + dy * 0.5 <= radius * 0.866:
                            self.maze[y][x]['active'] = True
        
        elif self.shape == 'diamond':
            for y in range(self.grid_size):
                for x in range(self.grid_size):
                    if abs(x - center) + abs(y - center) <= self.grid_size // 2 - 1:
                        self.maze[y][x]['active'] = True
        
        elif self.shape == 'car':
            # Simple car shape
            for y in range(self.grid_size):
                for x in range(self.grid_size):
                    # Body (rectangle)
                    if (center - 3 <= x <= center + 3 and center - 1 <= y <= center + 2):
                        self.maze[y][x]['active'] = True
                    # Roof (smaller rectangle on top)
                    elif (center - 2 <= x <= center + 2 and center - 3 <= y <= center - 1):
                        self.maze[y][x]['active'] = True
                    # Wheels
                    elif ((x == center - 3 or x == center + 3) and y == center + 3):
                        self.maze[y][x]['active'] = True
    
    def generate(self):
        """Generate maze within the shape"""
        # Find starting cell (first active cell)
        start_x, start_y = None, None
        for y in range(self.grid_size):
            for x in range(self.grid_size):
                if self.maze[y][x]['active']:
                    start_x, start_y = x, y
                    break
            if start_x is not None:
                break
        
        if start_x is None:
            return
        
        stack = [(start_x, start_y)]
        self.maze[start_y][start_x]['visited'] = True
        
        while stack:
            x, y = stack[-1]
            
            neighbors = []
            # Check all four directions
            for dx, dy, direction, opposite in [
                (0, -1, 'top', 'bottom'),
                (1, 0, 'right', 'left'),
                (0, 1, 'bottom', 'top'),
                (-1, 0, 'left', 'right')
            ]:
                nx, ny = x + dx, y + dy
                if (0 <= nx < self.grid_size and 0 <= ny < self.grid_size and
                    self.maze[ny][nx]['active'] and not self.maze[ny][nx]['visited']):
                    neighbors.append((direction, nx, ny, opposite))
            
            if neighbors:
                direction, nx, ny, opposite = random.choice(neighbors)
                
                # Remove walls
                self.maze[y][x][direction] = False
                self.maze[ny][nx][opposite] = False
                
                self.maze[ny][nx]['visited'] = True
                stack.append((nx, ny))
            else:
                stack.pop()
    
    def solve(self):
        """Solve shaped maze using BFS"""
        from collections import deque
        
        # Find start and end positions
        start_x = start_y = None
        end_x = end_y = None
        
        for y in range(self.grid_size):
            for x in range(self.grid_size):
                if self.maze[y][x]['active']:
                    if start_x is None:
                        start_x, start_y = x, y
                    end_x, end_y = x, y
        
        if start_x is None or end_x is None:
            return []
        
        # BFS
        queue = deque([(start_x, start_y, [(start_x, start_y)])])
        visited = {(start_x, start_y)}
        
        while queue:
            x, y, path = queue.popleft()
            
            if x == end_x and y == end_y:
                return path
            
            cell = self.maze[y][x]
            
            # Check all four directions
            for dx, dy, wall in [(0, -1, 'top'), (1, 0, 'right'), (0, 1, 'bottom'), (-1, 0, 'left')]:
                nx, ny = x + dx, y + dy
                if (0 <= nx < self.grid_size and 0 <= ny < self.grid_size and
                    self.maze[ny][nx]['active'] and not cell[wall] and (nx, ny) not in visited):
                    visited.add((nx, ny))
                    queue.append((nx, ny, path + [(nx, ny)]))
        
        return []
    
    def save_image(self, filename='shaped_maze.png', show_solution=False):
        """Save shaped maze as PNG image"""
        img_width = self.grid_size * self.cell_size + 1
        img_height = self.grid_size * self.cell_size + 1
        
        img = Image.new('RGB', (img_width, img_height), 'white')
        draw = ImageDraw.Draw(img)
        
        # Draw solution if requested
        if show_solution:
            solution = self.solve()
            if solution:
                for i in range(len(solution) - 1):
                    x1, y1 = solution[i]
                    x2, y2 = solution[i + 1]
                    
                    cx1 = x1 * self.cell_size + self.cell_size // 2
                    cy1 = y1 * self.cell_size + self.cell_size // 2
                    cx2 = x2 * self.cell_size + self.cell_size // 2
                    cy2 = y2 * self.cell_size + self.cell_size // 2
                    
                    draw.line([(cx1, cy1), (cx2, cy2)], fill='red', width=4)
        
        # Draw only active cells
        for y in range(self.grid_size):
            for x in range(self.grid_size):
                if not self.maze[y][x]['active']:
                    continue
                
                cell = self.maze[y][x]
                x1 = x * self.cell_size
                y1 = y * self.cell_size
                x2 = x1 + self.cell_size
                y2 = y1 + self.cell_size
                
                # Only draw walls between active cells
                if cell['top'] and (y == 0 or not self.maze[y-1][x]['active']):
                    draw.line([(x1, y1), (x2, y1)], fill='black', width=3)
                elif cell['top']:
                    draw.line([(x1, y1), (x2, y1)], fill='black', width=3)
                
                if cell['right'] and (x == self.grid_size-1 or not self.maze[y][x+1]['active']):
                    draw.line([(x2, y1), (x2, y2)], fill='black', width=3)
                elif cell['right']:
                    draw.line([(x2, y1), (x2, y2)], fill='black', width=3)
                
                if cell['bottom'] and (y == self.grid_size-1 or not self.maze[y+1][x]['active']):
                    draw.line([(x1, y2), (x2, y2)], fill='black', width=3)
                elif cell['bottom']:
                    draw.line([(x1, y2), (x2, y2)], fill='black', width=3)
                
                if cell['left'] and (x == 0 or not self.maze[y][x-1]['active']):
                    draw.line([(x1, y1), (x1, y2)], fill='black', width=3)
                elif cell['left']:
                    draw.line([(x1, y1), (x1, y2)], fill='black', width=3)
        
        # Find start and end positions
        start_x = start_y = None
        end_x = end_y = None
        
        for y in range(self.grid_size):
            for x in range(self.grid_size):
                if self.maze[y][x]['active']:
                    if start_x is None:
                        start_x, start_y = x, y
                    end_x, end_y = x, y
        
        # Draw START marker
        if start_x is not None:
            sx = start_x * self.cell_size + self.cell_size // 2
            sy = start_y * self.cell_size + self.cell_size // 2
            draw.ellipse([sx-12, sy-12, sx+12, sy+12], 
                        fill='green', outline='darkgreen', width=2)
        
        # Draw FINISH marker
        if end_x is not None:
            fx = end_x * self.cell_size + self.cell_size // 2
            fy = end_y * self.cell_size + self.cell_size // 2
            draw.ellipse([fx-12, fy-12, fx+12, fy+12], 
                        fill='red', outline='darkred', width=2)
        
        img.save(filename)
        print(f"Shaped maze ({self.shape}) saved as {filename}")

