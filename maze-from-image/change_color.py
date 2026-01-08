from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage


# Load the image
#img = Image.open('input_image.png').convert('RGBA')
#img = Image.open('car_maze_puzzle.png').convert('RGBA')
img = Image.open('car_maze_solved.png').convert('RGBA')
img_array = np.array(img)

# Create a mask for the white content (the car/maze shape)
# Detect white or near-white pixels (background of the car shape)
white_threshold = 200
white_mask = (img_array[:, :, 0] >= white_threshold) & \
             (img_array[:, :, 1] >= white_threshold) & \
             (img_array[:, :, 2] >= white_threshold)

# Flood fill from corners to find the outer black area
# This helps identify what's "outside" vs "inside"
outer_mask = np.zeros(white_mask.shape, dtype=bool)
filled = ndimage.binary_fill_holes(white_mask)

# The outer area is everything that's not part of the filled white region
outer_mask = ~filled

# Create result starting with original image
result = img_array.copy()

# Change only the outer black area to white
result[outer_mask] = [255, 255, 255, 255]

# Create outline around the car/maze shape boundary
# Erode the outer mask to create the outline just outside the car shape
kernel = np.ones((5, 5), dtype=bool)
eroded_outer = ndimage.binary_erosion(outer_mask, structure=kernel)
outline_mask = outer_mask & ~eroded_outer

# Draw black outline (only in the outer area, not touching interior)
result[outline_mask] = [0, 0, 0, 255]

# Convert back to image and save
output_img = Image.fromarray(result)
output_img.save('output_image.png')
print("Image processed successfully! Saved as 'output_image.png'")

# Optional: Display the result
# output_img.show()