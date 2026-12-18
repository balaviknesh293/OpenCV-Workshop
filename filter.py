import cv2

img = cv2.imread("image.jpg")

hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)

lower_blue = (95, 85, 70)
upper_blue = (135, 255, 255)

mask = cv2.inRange(hsv, lower_blue, upper_blue)

result = cv2.bitwise_and(img, img, mask=mask)

cv2.imshow("Original", img)
cv2.imshow("Mask", mask)
cv2.imshow("Blue Colour Detection", result)

cv2.waitKey(0)
cv2.destroyAllWindows()