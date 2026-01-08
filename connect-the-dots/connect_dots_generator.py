import cv2
import numpy as np
from PIL import Image, ImageDraw
import argparse

def generate_connect_dots(input_path, output_path, dot_spacing=10, dot_size=3, 
                          black_threshold=50, show_numbers=False):
    """
    Convert black lines in an image to connect-the-dots style.
    
    Parameters:
    -----------
    input_path : str
        Path to input image
    output_path : str
        Path to save output image
    dot_spacing : int
        Distance between dots in pixels (default: 10)
    dot_size : int
        Radius of each dot in pixels (default: 3)
    black_threshold : int
        Threshold to consider a pixel as black (0-255, default: 50)
    show_numbers : bool
        Whether to show numbers next to dots (default: False)
    """
    
    # Read the image
    img = cv2.imread(input_path)
    if img is None:
        raise ValueError(f"Could not read image from {input_path}")
    
    # Convert to RGB for PIL
    img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    
    # Create output image starting with white background
    output = Image.new('RGB', (img_rgb.shape[1], img_rgb.shape[0]), 'white')
    draw = ImageDraw.Draw(output)
    
    # Identify black pixels (pixels where all channels are below threshold)
    black_mask = np.all(img_rgb < black_threshold, axis=2)
    
    # Find contours of black lines
    black_uint8 = (black_mask * 255).astype(np.uint8)
    contours, _ = cv2.findContours(black_uint8, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
    
    dot_number = 1
    all_dots = []
    
    # Process each contour
    for contour in contours:
        # Skip very small contours
        if len(contour) < 3:
            continue
        
        # Approximate the contour to reduce points
        epsilon = 0.5
        approx = cv2.approxPolyDP(contour, epsilon, False)
        
        # Get points along the contour at specified spacing
        contour_points = []
        for i in range(len(approx)):
            contour_points.append(approx[i][0])
        
        # Sample points along the contour based on dot_spacing
        dots = []
        if len(contour_points) > 0:
            dots.append(tuple(contour_points[0]))
            
            current_distance = 0
            for i in range(1, len(contour_points)):
                p1 = contour_points[i-1]
                p2 = contour_points[i]
                segment_length = np.sqrt((p2[0]-p1[0])**2 + (p2[1]-p1[1])**2)
                
                if current_distance + segment_length >= dot_spacing:
                    # Add point
                    ratio = (dot_spacing - current_distance) / segment_length
                    new_point = (
                        int(p1[0] + ratio * (p2[0] - p1[0])),
                        int(p1[1] + ratio * (p2[1] - p1[1]))
                    )
                    dots.append(new_point)
                    current_distance = 0
                    
                    # Check if we need more points on this segment
                    remaining = segment_length - (dot_spacing - current_distance)
                    while remaining >= dot_spacing:
                        ratio += dot_spacing / segment_length
                        new_point = (
                            int(p1[0] + ratio * (p2[0] - p1[0])),
                            int(p1[1] + ratio * (p2[1] - p1[1]))
                        )
                        dots.append(new_point)
                        remaining -= dot_spacing
                    current_distance = remaining
                else:
                    current_distance += segment_length
        
        all_dots.extend(dots)
    
    # Draw dots
    for i, dot in enumerate(all_dots):
        # Draw the dot
        draw.ellipse([dot[0]-dot_size, dot[1]-dot_size, 
                     dot[0]+dot_size, dot[1]+dot_size], 
                    fill='black')
        
        # Optionally draw numbers
        if show_numbers:
            draw.text((dot[0]+dot_size+2, dot[1]-dot_size-2), 
                     str(i+1), fill='gray')
    
    # Save output
    output.save(output_path)
    print(f"Connect-the-dots image saved to {output_path}")
    print(f"Total dots: {len(all_dots)}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='Generate connect-the-dots image from input')
#    parser.add_argument('input', help='Input image path')
#    parser.add_argument('output', help='Output image path')
    parser.add_argument("--input", default="input/test.png",help="Path to input image")
    parser.add_argument("--output", default="output/test.png", help="Path to save output image")
    parser.add_argument('--dot-spacing', type=int, default=55, 
                       help='Distance between dots in pixels (default: 10)')
    parser.add_argument('--dot-size', type=int, default=2,
                       help='Radius of dots in pixels (default: 3)')
    parser.add_argument('--black-threshold', type=int, default=50,
                       help='Threshold for black detection 0-255 (default: 50)')
    parser.add_argument('--show-numbers', action='store_true',
                       help='Show numbers next to dots')
    
    args = parser.parse_args()
    
    generate_connect_dots(
        args.input,
        args.output,
        dot_spacing=args.dot_spacing,
        dot_size=args.dot_size,
        black_threshold=args.black_threshold,
        show_numbers=args.show_numbers
    )