import cv2
import os


PHOTO_DIR = "photos"      # Folder containing the original photos
BW_DIR = "photos_bw"      # Folder where black & white photos will be saved


# Create the output folder if it does not exist yet
if not os.path.exists(BW_DIR):
    os.makedirs(BW_DIR)


def apply_bw_filter(filename):
    # Build the full path to the input image based on the filename
    input_path = os.path.join(PHOTO_DIR, filename)
    
    # Split filename into name and extension so we can append "_bw" before the extension
    name, ext = os.path.splitext(filename)
    new_filename = f"{name}_bw{ext}"  # Append _bw before extension
    output_path = os.path.join(BW_DIR, new_filename)  # Full path for the output image

    # Read the input image from disk
    image = cv2.imread(input_path)
    if image is None:
        # If loading fails, print an error and return False to indicate failure
        print(f"Failed to load image: {input_path}")
        return False

    # Convert the image from BGR (OpenCV default) to grayscale (black & white)
    bw_image = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    
    # Save the grayscale image to the output path
    cv2.imwrite(output_path, bw_image)
    print(f"Saved black and white photo: {output_path}")
    return True  # Indicate success


# Allow this script to be run from the command line:
# python bw_filter.py <filename>
if __name__ == "__main__":
    import sys
    # Require exactly one argument: the filename of the input image
    if len(sys.argv) != 2:
        print("Usage: python bw_filter.py <filename>")
        exit(1)
    # Call the filter function with the provided filename
    apply_bw_filter(sys.argv[1])
