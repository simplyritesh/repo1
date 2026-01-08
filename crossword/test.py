from crossword_generator import CrosswordGenerator
# Basic crossword (right and down only)
words = ['PYTHON', 'CODE', 'JAVA', 'DEBUG']
crossword = CrosswordGenerator(rows=10, cols=10, words=words)
crossword.place_words()
crossword.generate_image('output.png')

# All directions allowed
crossword = CrosswordGenerator(
    rows=15, 
    cols=15, 
    words=['HELLO', 'WORLD', 'CODE'],
    directions=['right', 'down', 'left', 'up']
)
crossword.place_words()
crossword.generate_image('crossword.png', cell_size=60, show_letters=True)

# Generate puzzle + solution
crossword.generate_image('puzzle.png', show_letters=False)  # Empty grid
crossword.generate_image('solution.png', show_letters=True)  # With letters