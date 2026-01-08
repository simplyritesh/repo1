from PIL import Image
import numpy as np
import cv2
import os

def convert_to_svg_simple(input_file, output_file='output.svg'):
    """Convert image to SVG - simple and reliable version"""
    try:
        # Load image
        img = Image.open(input_file).convert('RGB')
        img_array = np.array(img)
        
        # Convert to grayscale
        gray = cv2.cvtColor(img_array, cv2.COLOR_RGB2GRAY)
        
        # Get dimensions
        height, width = gray.shape
        
        # Threshold to get black pixels
        _, binary = cv2.threshold(gray, 127, 255, cv2.THRESH_BINARY_INV)
        
        # Create simple SVG with image embedded
        svg_content = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" 
     xmlns:xlink="http://www.w3.org/1999/xlink"
     width="{width}" height="{height}" 
     viewBox="0 0 {width} {height}">
  <rect width="100%" height="100%" fill="white"/>
'''
        
        # Find contours
        contours, hierarchy = cv2.findContours(binary, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
        
        print(f"Found {len(contours)} contours")
        
        # Draw contours as paths
        for i, contour in enumerate(contours):
            if len(contour) < 3:
                continue
            
            # Simplify contour
            epsilon = 0.5
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            if len(approx) < 3:
                continue
            
            # Build path
            path = "M "
            for point in approx:
                x, y = point[0]
                path += f"{x},{y} "
            path += "Z"
            
            # Determine if this should be filled (use hierarchy)
            fill_color = "black"
            
            svg_content += f'  <path d="{path}" fill="{fill_color}"/>\n'
        
        svg_content += '</svg>'
        
        # Write file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(svg_content)
        
        file_size = os.path.getsize(output_file)
        print(f"✓ Created {output_file} ({file_size / 1024:.1f} KB)")
        print(f"✓ Dimensions: {width}x{height}")
        print(f"\nTo view: Drag {output_file} into Chrome/Firefox")
        
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python convert_svg.py <image_file> [output.svg]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2] if len(sys.argv) > 2 else 'output.svg'
    
    if not os.path.exists(input_file):
        print(f"Error: '{input_file}' not found!")
        sys.exit(1)
    
    convert_to_svg_simple(input_file, output_file)