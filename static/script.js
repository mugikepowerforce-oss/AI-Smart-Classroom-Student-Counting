console.log("JavaScript file is loaded!");
const videoFile = document.getElementById("videoFile");
const startBtn = document.getElementById("startBtn");
const videoDisplay = document.getElementById("videoDisplay");
const studentCount = document.getElementById("studentCount");

startBtn.addEventListener("click", async function () {
    console.log("Start Detection button clicked!");

    if (videoFile.files.length === 0) {
        alert("Please upload a classroom video!");
        return;
    }

    const file = videoFile.files[0];

    // Prepare video for upload
    const formData = new FormData();

    formData.append("video", file);

    videoDisplay.innerHTML = "<p>Uploading video...</p>";

    try {

        // Send video to Flask
        console.log("Sending video to Flask...");
        console.log("Selected video:", file.name);
        console.log("Video size:", file.size);
        console.log("Sending video to Flask...");
        const response = await fetch("/upload", {
            method: "POST",
            body: formData
        });
        console.log("Flask response status:", response.status);
        console.log("Response received from Flask:", response.status);

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error);
        }
        // Update student count on dashboard
         studentCount.textContent = result.student_count;

        videoDisplay.innerHTML = `
            <video controls width="100%" style="max-height: 500px;">
            <source src="/processed/${encodeURIComponent(result.processed_video)}" type="video/mp4">
            Your browser does not support video playback.
            </video>

        `;

    } catch (error) {

        videoDisplay.innerHTML = `<p>Error: ${error.message}</p>`;

    }

});