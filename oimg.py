import cv2

img = cv2.imread("image.jpg")

if img is not None:
    print("Image loaded successfully")
    print(img.shape)
else:
    print("Image not found")