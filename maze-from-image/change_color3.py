from PIL import Image
import numpy as np
from scipy import ndimage

# Load the original image with maze content
img1 = Image.open('car_image2_solved_raw.png').convert('RGBA')
img1_array = np.array(img1)

# Load the mask image (white = keep, black/transparent = outside)
img2 = Image.open('car_image2.png').convert('RGBA')
img2_array = np.array(img2)

# Ensure both images are the same size
if img1_array.shape != img2_array.shape:
    # Resize img2 to match img1
    img2 = img2.resize((img1_array.shape[1], img1_array.shape[0]), Image.LANCZOS)
    img2_array = np.array(img2)

print(f"Image 1 shape: {img1_array.shape}")
print(f"Image 2 shape: {img2_array.shape}")

# Create mask from img2 - white areas are interior (True), black/transparent are exterior (False)
# Check if pixel is white (high RGB values)
white_threshold = 200
interior_mask = (img2_array[:, :, 0] >= white_threshold) & \
                (img2_array[:, :, 1] >= white_threshold) & \
                (img2_array[:, :, 2] >= white_threshold)

# Exterior is everything that's not interior
exterior_mask = ~interior_mask

print(f"Interior pixels: {np.sum(interior_mask)}")
print(f"Exterior pixels: {np.sum(exterior_mask)}")

# Start with white background
result = np.full_like(img1_array, 255)
result[:, :, 3] = 255

# Copy all interior pixels from img1 (preserves all maze content exactly)
result[interior_mask] = img1_array[interior_mask]

# Create outline by dilating the interior into the exterior
kernel_size = 8  # Adjust for thicker/thinner border
kernel = np.ones((kernel_size, kernel_size), dtype=bool)
dilated_interior = ndimage.binary_dilation(interior_mask, structure=kernel)

# Outline is where dilated interior overlaps with exterior
outline_mask = dilated_interior & exterior_mask

# Draw black outline
result[outline_mask] = [0, 0, 0, 255]

print(f"Outline pixels: {np.sum(outline_mask)}")

# Convert back to image and save
output_img = Image.fromarray(result)
output_img.save('car_image2_solved.png')
print("Image processed successfully! Saved as 'car_image2_solved.png'")

# Optional: Save debug visualization
debug_img = np.zeros((img1_array.shape[0], img1_array.shape[1], 3), dtype=np.uint8)
debug_img[interior_mask] = [0, 255, 0]  # Green = interior (kept)
debug_img[exterior_mask] = [255, 0, 0]  # Red = exterior (white background)
debug_img[outline_mask] = [0, 0, 255]   # Blue = outline
Image.fromarray(debug_img).save('debug_masks.png')
print("Debug visualization saved as 'debug_masks.png'")