from fileinput import filename
import os
import cv2
import subprocess
from flask import Flask, render_template, request, jsonify,send_from_directory
from werkzeug.utils import secure_filename
from ultralytics import YOLO


print("APP.PY IS RUNNING!", flush=True)
app = Flask(__name__)
# Load YOLO model
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
model_path = os.path.join(BASE_DIR, "yolov8n.pt")
model = YOLO(model_path)

# Project directory


# Upload folder
UPLOAD_FOLDER = os.path.join(BASE_DIR, "uploads")
PROCESSED_FOLDER = os.path.join(BASE_DIR, "processed")
print("Processed folder path:", PROCESSED_FOLDER, flush=True)
print("Files in processed folder:", os.listdir(PROCESSED_FOLDER), flush=True)

# Create uploads folder automatically
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER
app.config["PROCESSED_FOLDER"] = PROCESSED_FOLDER
# Allowed video formats
ALLOWED_EXTENSIONS = {"mp4", "avi", "mov", "mkv"}


# Check video extension
def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def process_video(input_path, output_path):

    # Open uploaded video
    cap = cv2.VideoCapture(input_path)

    if not cap.isOpened():
        raise ValueError("Could not open uploaded video")

    # Get video properties
    fps = cap.get(cv2.CAP_PROP_FPS)
    width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frame_number = 0
    max_people_count=0

    # Create output video
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")

    out = cv2.VideoWriter(
        output_path,
        fourcc,
        fps if fps > 0 else 25,
        (width, height)
    )
    if not out.isOpened():
        raise RuntimeError("Could not create output video!")
    
        
        
        

    try:

        while cap.isOpened():

            success, frame = cap.read()

            if not success:
                break
            frame_number += 1

            if frame_number % 100 == 0:
                 print(f"Processing: {frame_number} / {total_frames} frames",flush=True)

            # Run YOLO detection
            results = model(frame, conf=0.70, classes=[0])

            # Count detected people
            people_count = len(results[0].boxes)
            # Update maximum people count
            if people_count > max_people_count:
                 max_people_count = people_count
   

            # Draw bounding boxes
            annotated_frame = results[0].plot()

            # Display people count
            cv2.putText(
                annotated_frame,
                f"People Count: {people_count}",
                (20, 50),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 255, 0),
                2
            )

            # Save processed frame
            out.write(annotated_frame)

    finally:
        cap.release()
        out.release()
    return max_people_count

def convert_video(input_path, output_path):

    ffmpeg_path = r"C:\Users\Hiii\Downloads\ffmpeg-9.1-essentials_build\ffmpeg-9.1-essentials_build\bin\ffmpeg.exe"

    command = [
        ffmpeg_path,
        "-i", input_path,
        "-c:v", "libx264",
        "-preset", "fast",
        "-crf", "23",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-movflags", "+faststart",
        "-y",
        output_path
    ]

    subprocess.run(command, check=True, capture_output=True, text=True)
# Homepage
@app.route("/")
def home():
    print("HOMEPAGE OPENED", flush=True)
    return render_template("index.html")

@app.route("/processed/<filename>")
def get_processed_video(filename):
    print("REQUESTED VIDEO:", filename, flush=True)

    return send_from_directory(
        app.config["PROCESSED_FOLDER"],
        filename
    )
    


# Video upload route
@app.route("/upload", methods=["POST"])
def upload_video():
    print("UPLOAD ROUTE STARTED", flush=True)
 
    

    if "video" not in request.files:
        return jsonify({"error": "No video uploaded"}), 400

    file = request.files["video"]

    if file.filename == "":
        return jsonify({"error": "No video selected"}), 400

    if file and allowed_file(file.filename):

        filename = secure_filename(file.filename)

        # Save original video
        input_path = os.path.join(
            app.config["UPLOAD_FOLDER"], filename
        )

        file.save(input_path)

        # Create processed video filename
        # Create temporary and final video filenames
        temp_filename = "temp_" + filename
        processed_filename = "processed_" + os.path.splitext(filename)[0] + "_h264.mp4"

        temp_path = os.path.join(
        app.config["PROCESSED_FOLDER"],
        temp_filename
        )

        output_path = os.path.join(
        app.config["PROCESSED_FOLDER"],
        processed_filename
        )
        

        try:
            # Process video using YOLO
            # Process video using YOLO
            # Process video using YOLO
            print("YOLO IS PROCESSING THE VIDEO...", flush=True)
            max_people_count = process_video(input_path, temp_path)

            print("Maximum people detected:", max_people_count, flush=True)

            print("CONVERTING VIDEO TO H264...", flush=True)
            convert_video(temp_path, output_path)

            # Delete temporary video
            os.remove(temp_path)

            print("VIDEO PROCESSED SUCCESSFULLY!", flush=True)

            return jsonify({
              "message": "Video processed successfully!",
              "filename": filename,
              "processed_video": processed_filename,
              "student_count": max_people_count
})
        except Exception as e:
            return jsonify({"error": str(e)}), 500

    return jsonify({"error": "Unsupported video format"}), 400

if __name__ == "__main__":
    print(app.url_map, flush=True)
    app.run(debug=True, use_reloader=False)
    print("REGISTERED ROUTES:", app.url_map, flush=True)

