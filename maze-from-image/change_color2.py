from PIL import Image
import numpy as np
from scipy import ndimage
from skimage import morphology, segmentation

# Load the image
img = Image.open('car_image2_solved_raw.png').convert('RGBA')
img_array = np.array(img)

print("Image shape:", img_array.shape)

# Get dimensions
h, w = img_array.shape[:2]

# Create a mask for the white/light content (the car shape background)
white_threshold = 200
light_mask = (img_array[:, :, 0] >= white_threshold) & \
             (img_array[:, :, 1] >= white_threshold) & \
             (img_array[:, :, 2] >= white_threshold)

print("Light pixels:", np.sum(light_mask))

# First, slightly dilate the light mask to ensure the car shape is fully enclosed
closing_kernel = np.ones((3, 3), dtype=bool)
closed_light = ndimage.binary_closing(light_mask, structure=closing_kernel, iterations=2)

# Use flood fill from all edges to identify the outer black region
dark_mask = ~closed_light

# Flood fill from top-left corner
try:
    padded = np.pad(dark_mask, 1, constant_values=True)
    flooded = morphology.flood(padded, (0, 0), connectivity=1)
    outer_mask = flooded[1:-1, 1:-1]
except:
    # Alternative: use connected components
    from scipy.ndimage import label
    labeled, num_features = label(dark_mask)
    # Find which label touches the edges
    edge_labels = set()
    edge_labels.update(labeled[0, :])
    edge_labels.update(labeled[-1, :])
    edge_labels.update(labeled[:, 0])
    edge_labels.update(labeled[:, -1])
    edge_labels.discard(0)
    
    outer_mask = np.isin(labeled, list(edge_labels))

print("Outer pixels:", np.sum(outer_mask))

# The interior includes EVERYTHING that's not the outer black background
interior_mask = ~outer_mask

# Start with white background
result = np.full_like(img_array, 255)
result[:, :, 3] = 255

# First, copy ALL interior pixels from original image
# This preserves everything inside exactly as it was
result[interior_mask] = img_array[interior_mask]

# Now create and draw the outline ONLY in areas that are still white (outer areas)
# This ensures we never overwrite any interior pixels
kernel_size = 4
kernel = np.ones((kernel_size, kernel_size), dtype=bool)
eroded_outer = ndimage.binary_erosion(outer_mask, structure=kernel, iterations=1)
outline_mask = outer_mask & ~eroded_outer

# Only draw outline where the result is still white (hasn't been filled with interior)
white_result = (result[:, :, 0] == 255) & (result[:, :, 1] == 255) & (result[:, :, 2] == 255)
outline_mask = outline_mask & white_result

# Draw black outline
result[outline_mask] = [0, 0, 0, 255]

print("Interior pixels preserved:", np.sum(interior_mask))
print("Check: light + interior should be close to total:", np.sum(light_mask) + np.sum(~light_mask & interior_mask))

# Convert back to image and save
output_img = Image.fromarray(result)
output_img.save('car_image2_solved2.png')
print("Image processed successfully! Saved as 'car_image2_solved.png'")

# Optional: Save debug masks
debug_img = np.zeros((h, w, 3), dtype=np.uint8)
debug_img[outer_mask] = [255, 0, 0]  # Red = outer
debug_img[interior_mask] = [0, 255, 0]  # Green = interior
debug_img[outline_mask] = [0, 0, 255]  # Blue = outline
Image.fromarray(debug_img).save('debug_masks.png')
print("Debug masks saved to debug_masks.png")