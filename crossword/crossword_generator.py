from PIL import Image, ImageDraw, ImageFont
import random
import os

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
    
    def generate_clues_file(self, output_file='crossword_clues.txt'):
        """Generate a separate file with clues/keys"""
        with open(output_file, 'w') as f:
            f.write("CROSSWORD CLUES\n")
            f.write("=" * 50 + "\n\n")
            
            for i, word_info in enumerate(self.placed_words, 1):
                direction = word_info['direction']
                word = word_info['word'].upper()
                f.write(f"{i} {direction} = {word}\n")
            
            f.write("\n" + "=" * 50 + "\n")
            f.write(f"Total words: {len(self.placed_words)}\n")
        
        print(f"Clues saved to {output_file}")
    
    def generate_image(self, output_file='crossword.png', cell_size=50, show_letters=True):
        """Generate crossword image with numbered clues"""
        # Calculate image size
        width = self.cols * cell_size
        height = self.rows * cell_size
        
        # Create image
        img = Image.new('RGB', (width, height), 'white')
        draw = ImageDraw.Draw(img)
        
        # Try to load fonts
        try:
            font = ImageFont.truetype("arial.ttf", cell_size // 2)
            small_font = ImageFont.truetype("arial.ttf", cell_size // 4)
            medium_font = ImageFont.truetype("arial.ttf", cell_size // 3)
        except:
            font = ImageFont.load_default()
            small_font = ImageFont.load_default()
            medium_font = ImageFont.load_default()
        
        # Create a map of starting positions to clue numbers
        clue_map = {}
        for i, word_info in enumerate(self.placed_words, 1):
            key = (word_info['row'], word_info['col'])
            if key not in clue_map:
                clue_map[key] = []
            clue_map[key].append(i)
        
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
                    
                    # Draw clue number if this is a word start
                    if (row, col) in clue_map:
                        clue_numbers = clue_map[(row, col)]
                        clue_text = ','.join(map(str, clue_numbers))
                        draw.text((x + 2, y + 2), clue_text, fill='blue', font=medium_font)
                    
                    # Draw letter if show_letters is True
                    if show_letters:
                        # Center the text
                        text = cell_value
                        bbox = draw.textbbox((0, 0), text, font=font)
                        text_width = bbox[2] - bbox[0]
                        text_height = bbox[3] - bbox[1]
                        
                        text_x = x + (cell_size - text_width) // 2
                        text_y = y + (cell_size - text_height) // 2
                        
                        draw.text((text_x, text_y), text, fill='black', font=font)
                else:
                    # Draw gray cell instead of black
                    draw.rectangle([x, y, x + cell_size, y + cell_size], 
                                 fill='gray', outline='darkgray')
        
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
    import os
    
    parser = argparse.ArgumentParser(description='Generate a crossword puzzle')
    parser.add_argument('--rows', type=int, required=True, help='Number of rows')
    parser.add_argument('--cols', type=int, required=True, help='Number of columns')
    
    # Words input - either from command line or file
    word_group = parser.add_mutually_exclusive_group(required=True)
    word_group.add_argument('--words', nargs='+', help='Words for crossword (space separated)')
    word_group.add_argument('--words-file', type=str, help='Text file with words (one per line)')
    
    parser.add_argument('--word-count', type=int, help='Number of words to use (randomly selected if more available)')
    parser.add_argument('--directions', nargs='+', default=['right', 'down'], 
                       choices=['right', 'down', 'left', 'up'],
                       help='Allowed directions (default: right down)')
    parser.add_argument('--output', default='crossword', help='Output filename base (without extension)')
    parser.add_argument('--clues', default='crossword_clues.txt', help='Clues output filename')
    parser.add_argument('--cell-size', type=int, default=50, help='Cell size in pixels')
    parser.add_argument('--only-puzzle', action='store_true', help='Generate only puzzle (no solution)')
    parser.add_argument('--only-solution', action='store_true', help='Generate only solution (no puzzle)')
    
    args = parser.parse_args()
    
    # Get words from command line or file
    if args.words:
        words = args.words
    else:
        # Read words from file
        try:
            with open(os.path.join("input",args.words_file), 'r') as f:
#            with open(args.words_file, 'r') as f:
                words = [line.strip() for line in f if line.strip()]
            print(f"Loaded {len(words)} words from {args.words_file}")
        except FileNotFoundError:
            print(f"Error: File '{args.words_file}' not found!")
            sys.exit(1)
        except Exception as e:
            print(f"Error reading file: {e}")
            sys.exit(1)
    
    # Select random subset if word_count is specified
    if args.word_count and args.word_count < len(words):
        original_count = len(words)
        words = random.sample(words, args.word_count)
        print(f"Randomly selected {args.word_count} words from {original_count} available words")
    
    print(f"Using words: {', '.join(words)}\n")
    
    # Create crossword
    crossword = CrosswordGenerator(
        rows=args.rows,
        cols=args.cols,
        words=words,
        directions=args.directions
    )
    
    # Place words and generate
    crossword.place_words()
    crossword.print_grid()
    
    # Determine output filenames
    base_name = args.output
#    puzzle_file = f"{base_name}_puzzle.png"
#    solution_file = f"{base_name}_solution.png"
    folder_name = "output"
    puzzle_file = os.path.join(folder_name,base_name + "_puzzle.png")
    solution_file = os.path.join(folder_name,base_name + "_solution.png")
    
    print(f"\nFiles generated:")
    
    # Generate both puzzle and solution by default
    if not args.only_solution:
        crossword.generate_image(puzzle_file, cell_size=args.cell_size, show_letters=False)
        print(f"  - Puzzle (empty): {puzzle_file}")
    
    if not args.only_puzzle:
        crossword.generate_image(solution_file, cell_size=args.cell_size, show_letters=True)
        print(f"  - Solution: {solution_file}")
    
    # Always generate clues file
    crossword.generate_clues_file(args.clues)
    print(f"  - Clues file: {args.clues}")