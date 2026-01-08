from PIL import Image, ImageDraw, ImageFont
import random

class CrosswordGenerator:
    def __init__(self, rows, cols, words, directions=None):
        """
        Create a crossword puzzle image
        
        Args:
            rows: Number of rows in the grid
            cols: Number of columns in the grid
            words: List of words to place in the crossword
            directions: List of allowed directions ['right', 'down', 'left', 'up']
                       If None, defaults to ['right', 'down']
        """
        self.rows = rows
        self.cols = cols
        self.words = sorted(words, key=len, reverse=True)  # Place longer words first
        self.directions = directions if directions else ['right', 'down']
        
        # Initialize empty grid
        self.grid = [[' ' for _ in range(cols)] for _ in range(rows)]
        self.placed_words = []
        
    def place_words(self):
        """Attempt to place all words in the grid"""
        for word in self.words:
            placed = False
            attempts = 0
            max_attempts = 100
            
            while not placed and attempts < max_attempts:
                direction = random.choice(self.directions)
                row = random.randint(0, self.rows - 1)
                col = random.randint(0, self.cols - 1)
                
                if self.can_place_word(word, row, col, direction):
                    self.place_word(word, row, col, direction)
                    placed = True
                
                attempts += 1
            
            if not placed:
                print(f"Warning: Could not place word '{word}'")
    
    def can_place_word(self, word, row, col, direction):
        """Check if a word can be placed at the given position"""
        dr, dc = self.get_direction_delta(direction)
        
        # Check if word fits in grid
        end_row = row + dr * (len(word) - 1)
        end_col = col + dc * (len(word) - 1)
        
        if end_row < 0 or end_row >= self.rows or end_col < 0 or end_col >= self.cols:
            return False
        
        # Check each position
        for i, char in enumerate(word):
            r = row + dr * i
            c = col + dc * i
            
            current = self.grid[r][c]
            
            # Position must be empty or match the character
            if current != ' ' and current != char:
                return False
            
            # Check perpendicular cells (no adjacent words)
            if current == ' ':
                if not self.check_perpendicular(r, c, direction):
                    return False
        
        return True
    
    def check_perpendicular(self, row, col, direction):
        """Check that perpendicular cells are empty"""
        if direction in ['right', 'left']:
            # Check above and below
            if row > 0 and self.grid[row - 1][col] != ' ':
                return False
            if row < self.rows - 1 and self.grid[row + 1][col] != ' ':
                return False
        else:  # up or down
            # Check left and right
            if col > 0 and self.grid[row][col - 1] != ' ':
                return False
            if col < self.cols - 1 and self.grid[row][col + 1] != ' ':
                return False
        
        return True
    
    def place_word(self, word, row, col, direction):
        """Place a word in the grid"""
        dr, dc = self.get_direction_delta(direction)
        
        for i, char in enumerate(word):
            r = row + dr * i
            c = col + dc * i
            self.grid[r][c] = char.upper()
        
        self.placed_words.append({
            'word': word,
            'row': row,
            'col': col,
            'direction': direction
        })
    
    def get_direction_delta(self, direction):
        """Get row and column delta for a direction"""
        deltas = {
            'right': (0, 1),
            'left': (0, -1),
            'down': (1, 0),
            'up': (-1, 0)
        }
        return deltas[direction]
    
    def generate_image(self, output_file='crossword.png', cell_size=50, show_letters=True):
        """Generate crossword image"""
        # Calculate image size
        width = self.cols * cell_size
        height = self.rows * cell_size
        
        # Create image
        img = Image.new('RGB', (width, height), 'white')
        draw = ImageDraw.Draw(img)
        
        # Try to load a font
        try:
            font = ImageFont.truetype("arial.ttf", cell_size // 2)
            small_font = ImageFont.truetype("arial.ttf", cell_size // 4)
        except:
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
        
        # Draw grid
        for row in range(self.rows):
            for col in range(self.cols):
                x = col * cell_size
                y = row * cell_size
                
                cell_value = self.grid[row][col]
                
                if cell_value != ' ':
                    # Draw white cell with border
                    draw.rectangle([x, y, x + cell_size, y + cell_size], 
                                 fill='white', outline='gray', width=2)
                    
                    # Draw letter if show_letters is True
                    if show_letters:
                        # Center the text
                        text = cell_value
                        bbox = draw.textbbox((0, 0), text, font=font)
                        text_width = bbox[2] - bbox[0]
                        text_height = bbox[3] - bbox[1]
                        
                        text_x = x + (cell_size - text_width) // 2
                        text_y = y + (cell_size - text_height) // 2
                        
                        draw.text((text_x, text_y), text, fill='gray', font=font)
                else:
                    # Draw black cell
                    draw.rectangle([x, y, x + cell_size, y + cell_size], 
                                 fill='gray', outline='gray')
        
        # Save image
        img.save(output_file)
        print(f"Crossword saved to {output_file}")
        print(f"Successfully placed {len(self.placed_words)} out of {len(self.words)} words")
        
        return img
    
    def print_grid(self):
        """Print the grid to console"""
        for row in self.grid:
            print(' '.join(row))
        print()


# Example usage
if __name__ == "__main__":
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Generate a crossword puzzle')
    parser.add_argument('--rows', type=int, required=True, help='Number of rows')
    parser.add_argument('--cols', type=int, required=True, help='Number of columns')
    parser.add_argument('--words', nargs='+', required=True, help='Words for crossword (space separated)')
    parser.add_argument('--directions', nargs='+', default=['right', 'down'], 
                       choices=['right', 'down', 'left', 'up'],
                       help='Allowed directions (default: right down)')
    parser.add_argument('--output', default='crossword.png', help='Output filename')
    parser.add_argument('--cell-size', type=int, default=50, help='Cell size in pixels')
    parser.add_argument('--show-letters', action='store_true', help='Show letters in grid')
    parser.add_argument('--hide-letters', dest='show_letters', action='store_false', help='Hide letters (blank puzzle)')
    parser.set_defaults(show_letters=True)
    
    args = parser.parse_args()
    
    # Create crossword
    crossword = CrosswordGenerator(
        rows=args.rows,
        cols=args.cols,
        words=args.words,
        directions=args.directions
    )
    
    # Place words and generate
    crossword.place_words()
    crossword.print_grid()
    crossword.generate_image(args.output, cell_size=args.cell_size, show_letters=args.show_letters)
    """
if __name__ == "__main__":
    # Example 1: Simple crossword with default directions (right, down)
    words = ['PYTHON', 'CODE', 'PROGRAM', 'BUG', 'DEBUG', 'JAVA', 'DATA']
    
    crossword = CrosswordGenerator(rows=15, cols=15, words=words)
    crossword.place_words()
    crossword.print_grid()
    crossword.generate_image('crossword_simple.png', cell_size=50, show_letters=True)
    
    # Example 2: Crossword with all directions
    words2 = ['HELLO', 'WORLD', 'CODING', 'PUZZLE', 'GAME', 'FUN']
    
    crossword2 = CrosswordGenerator(
        rows=12, 
        cols=12, 
        words=words2,
        directions=['right', 'down', 'left', 'up']
    )
    crossword2.place_words()
    crossword2.print_grid()
    crossword2.generate_image('crossword_all_directions.png', cell_size=60, show_letters=True)
    
    # Example 3: Empty crossword (for puzzle solving)
    crossword3 = CrosswordGenerator(rows=10, cols=10, words=['CAT', 'DOG', 'BIRD', 'FISH'])
    crossword3.place_words()
    crossword3.generate_image('crossword_empty.png', cell_size=50, show_letters=False)
    crossword3.generate_image('crossword_solution.png', cell_size=50, show_letters=True)
    
    print("\nPlaced words:")
    for pw in crossword3.placed_words:
        print(f"  {pw['word']}: ({pw['row']}, {pw['col']}) going {pw['direction']}")
        """