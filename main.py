import cv2
from ultralytics import YOLO
print("Running video counting system")
# Load YOLO model
model = YOLO("yolov8n.pt")


# Open classroom video
cap = cv2.VideoCapture("dataset/videos/classroom2.mp4")

if not cap.isOpened():
    print("Video not found!")
    exit()
print("Video loaded successfully!")

while cap.isOpened():
    # Read video frame
    success, frame = cap.read()
    if not success:
        break

    # Detect people
    results = model(frame, conf=0.25)

    # Count people
    people_count = 0
    for box in results[0].boxes:
        class_id = int(box.cls[0])
        if class_id == 0:
            people_count += 1

    # Draw bounding boxes
    annotated_frame = results[0].plot()
    annotated_frame = cv2.resize(annotated_frame, (900, 600))

    # Display count
    cv2.putText(
        annotated_frame,
        f"People Count: {people_count}",
        (20, 50),
        cv2.FONT_HERSHEY_SIMPLEX,
        1,
        (0, 255, 0),
        2,
    )

    # Display video
    cv2.imshow("Smart Classroom Student Counting", annotated_frame)

    # Press q to quit
    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

cap.release()
cv2.destroyAllWindows()

