import cv2
import os
import sys

def check_image_size(path):
    if not os.path.exists(path):
        print(f"File not found: {path}")
        return

    img = cv2.imread(path)
    if img is None:
        print(f"Cannot read image: {path}")
        return

    # img.shape -> (height, width, channels) [web:354][web:360]
    height, width, channels = img.shape
    size_bytes = os.path.getsize(path)  # file size on disk [web:355][web:361]

    print(f"Image: {path}")
    print(f"  Width:    {width} px")
    print(f"  Height:   {height} px")
    print(f"  Channels: {channels}")
    print(f"  File size: {size_bytes} bytes")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python check_image_size.py <image_path>")
        sys.exit(1)

    image_path = sys.argv[1]
    check_image_size(image_path)


#Image: /home/sunrise/ISDN3000C_Final_Project/photos_vintage/20000101_001_085434_vintage.jpg
#Width:    640 px
#Height:   480 px
#Channels: 3
#File size: 54402 bytes