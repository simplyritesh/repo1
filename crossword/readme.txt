python crossword_generator.py --rows 10 --cols 12 --words hello world this is very funny --directions right down --output test_crossword --clues my_clues.txt

# Use all words from file
python crossword_generator.py --rows 10 --cols 12 --words-file words.txt

# Use only 5 random words from the file
python crossword_generator.py --rows 10 --cols 12 --words-file words.txt --word-count 5

# Use 3 random words from file, all directions
python crossword_generator.py --rows 8 --cols 8 --words-file words.txt --word-count 3 --directions right down left up

# Use specific words from command line
python crossword_generator.py --rows 10 --cols 12 --words hello world this is very funny

# Use 3 random words from those provided
python crossword_generator.py --rows 10 --cols 12 --words hello world this is very funny happy coding --word-count 3

# File with 50 words, randomly pick 10
python crossword_generator.py --rows 15 --cols 15 --words-file big_wordlist.txt --word-count 10

# File with 20 words, randomly pick 8, custom output name
python crossword_generator.py --rows 12 --cols 12 --words-file words.txt --word-count 8 --output my_puzzle

#file with 8 words, used all
python crossword_generator.py --rows 10 --cols 10 --words-file animals.txt --word-count 8 --output animals

