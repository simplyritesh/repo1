import os

def create_folder_if_not_exists(folder_path):
    """
    Create a folder if it doesn't already exist.
    
    Parameters:
    -----------
    folder_path : str
        Path to the folder to create
    
    Returns:
    --------
    bool
        True if folder was created, False if it already existed
    """
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        print(f"Created folder: {folder_path}")
        return True
    else:
        print(f"Folder already exists: {folder_path}")
        return False
    
# Example usage:
if __name__ == "__main__":
    # Create a folder
    create_folder_if_not_exists('output_images')
    