from PIL import Image
import numpy as np
from scipy import ndimage

def add_outline_to_maze(input_path='input_image.png', mask_path=None, output_path='output_image.png', 
                        outline_thickness=8, white_threshold=200):
    """
    Add a black outline around a maze image and change the outside background to white.
    
    Parameters:
    -----------
    input_path : str
        Path to the input image (the maze with content to preserve)
    mask_path : str, optional
        Path to the mask image (white = keep, black/transparent = outside).
        If None, will try to auto-detect the car shape from input image.
    output_path : str
        Path where the output image will be saved
    outline_thickness : int
        Thickness of the black outline in pixels (default: 8)
    white_threshold : int
        Threshold value (0-255) for detecting white pixels (default: 200)
    
    Returns:
    --------
    numpy.ndarray
        The processed image array
    """
    
    # Load the original image with maze content
    img1 = Image.open(input_path).convert('RGBA')
    img1_array = np.array(img1)
    
    if mask_path is not None:
        # Load the mask image (white = keep, black/transparent = outside)
        img2 = Image.open(mask_path).convert('RGBA')
        img2_array = np.array(img2)
        
        # Ensure both images are the same size
        if img1_array.shape != img2_array.shape:
            # Resize mask to match input image
            img2 = img2.resize((img1_array.shape[1], img1_array.shape[0]), Image.LANCZOS)
            img2_array = np.array(img2)
        
        print(f"Image shape: {img1_array.shape}")
        print(f"Mask shape: {img2_array.shape}")
        
        # Create mask from img2 - white areas are interior (True), black/transparent are exterior (False)
        interior_mask = (img2_array[:, :, 0] >= white_threshold) & \
                        (img2_array[:, :, 1] >= white_threshold) & \
                        (img2_array[:, :, 2] >= white_threshold)
    else:
        # Auto-detect: assume white pixels in input are the car shape
        print(f"Image shape: {img1_array.shape}")
        print("No mask provided, auto-detecting car shape...")
        
        light_mask = (img1_array[:, :, 0] >= white_threshold) & \
                     (img1_array[:, :, 1] >= white_threshold) & \
                     (img1_array[:, :, 2] >= white_threshold)
        
        # Use morphological closing to seal gaps
        from skimage import morphology
        closing_kernel = np.ones((3, 3), dtype=bool)
        closed_light = ndimage.binary_closing(light_mask, structure=closing_kernel, iterations=2)
        
        # Flood fill from edges to find outer region
        dark_mask = ~closed_light
        padded = np.pad(dark_mask, 1, constant_values=True)
        flooded = morphology.flood(padded, (0, 0), connectivity=1)
        outer_mask = flooded[1:-1, 1:-1]
        
        interior_mask = ~outer_mask
    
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
    kernel = np.ones((outline_thickness, outline_thickness), dtype=bool)
    dilated_interior = ndimage.binary_dilation(interior_mask, structure=kernel)
    
    # Outline is where dilated interior overlaps with exterior
    outline_mask = dilated_interior & exterior_mask
    
    # Draw black outline
    result[outline_mask] = [0, 0, 0, 255]
    
    print(f"Outline pixels: {np.sum(outline_mask)}")
    
    # Convert back to image and save
    output_img = Image.fromarray(result)
    output_img.save(output_path)
    print(f"Image processed successfully! Saved as '{output_path}'")
    
    return result


# Example usage:
if __name__ == "__main__":
    # With mask image (recommended)
    add_outline_to_maze(
        input_path='car_image1_solved_raw.png',
#        mask_path='car_image1.png',
        output_path='car_image1_solved.png',
        outline_thickness=8
    )
    
    # Without mask (auto-detect)
    # add_outline_to_maze(
    #     input_path='input_image.png',
    #     output_path='output_image.png',
    #     outline_thickness=8
    # )