from PIL import Image
import numpy as np
from scipy import ndimage


def add_outline_to_maze(input_path='input_image.png', output_path='output_image.png', 
                        outline_thickness=5, white_threshold=200):
    """
    Convert outer black area to white and add a black outline around the maze shape.
    Preserves all interior colors (gray lines, colored dots, etc.).
    
    Parameters:
    -----------
    input_path : str
        Path to the input image file (default: 'input_image.png')
    output_path : str
        Path to save the output image file (default: 'output_image.png')
    outline_thickness : int
        Thickness of the black outline border in pixels (default: 5)
    white_threshold : int
        Threshold value (0-255) for detecting white pixels (default: 200)
    
    Returns:
    --------
    PIL.Image
        The processed image
    """
    # Load the image
    img = Image.open(input_path).convert('RGBA')
    img_array = np.array(img)
    
    # Create a mask for the white content (the car/maze shape)
    # Detect white or near-white pixels (background of the car shape)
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
    kernel = np.ones((outline_thickness, outline_thickness), dtype=bool)
    eroded_outer = ndimage.binary_erosion(outer_mask, structure=kernel)
    outline_mask = outer_mask & ~eroded_outer
    
    # Draw black outline (only in the outer area, not touching interior)
    result[outline_mask] = [0, 0, 0, 255]
    
    # Convert back to image and save
    output_img = Image.fromarray(result)
    output_img.save(output_path)
    print(f"Image processed successfully! Saved as '{output_path}'")
    
    return output_img


# Example usage when running this file directly
if __name__ == "__main__":
    # Basic usage with defaults
    add_outline_to_maze()
    
    # Or with custom parameters
    # add_outline_to_maze('my_maze.png', 'my_output.png', outline_thickness=7)