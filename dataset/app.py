// Get HTML elements
const videoFile = document.getElementById("videoFile");
const startBtn = document.getElementById("startBtn");
const videoDisplay = document.getElementById("videoDisplay");

// Handle Start Detection button
startBtn.addEventListener("click", function () {

// Check whether a video is selected
if (videoFile.files.length === 0) {

    alert("Please upload a classroom video!");

    return;
}

// Get selected video
const file = videoFile.files[0];

// Display video name
videoDisplay.innerHTML = `
    <p>Selected Video: ${file.name}</p>
    <p>Ready for detection!</p>
`;

});