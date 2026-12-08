
const video = document.getElementById("my-video");

const snapshot = document.getElementById("snapshot");

const result = document.getElementById("detection-result");

const submitButton = document.getElementById("submit-photo");

const captureButton = document.getElementById("capture-button");

const startButton = document.getElementById("start-detection");

const stopButton = document.getElementById("stop-detection");

const submissionStatus =
    document.getElementById("submission-status");

const potentialPoints =
    document.getElementById("potential-points");


let model = null;
let labels = [];
let live = false;
let running = false;
let capturing = false;


// Shared variables for PyScript
window.photo_ready = false;
window.photo_confidence = 0;
window.photo_type = "";
window.user_system_ready = false;


const delay = ms =>
    new Promise(resolve => setTimeout(resolve, ms));


// Calculate points from confidence
function calculatePoints(confidence) {

    return Math.ceil(confidence / 10);
}


// Classify an image
async function classify(source) {

    if (!model) return null;

    let input;
    let output;

    try {

        input = tf.tidy(() =>

            tf.browser.fromPixels(source)
                .resizeBilinear([224, 224])
                .toFloat()
                .div(127.5)
                .sub(1)
                .expandDims(0)

        );

        output = model.predict(input);

        const scores = Array.from(await output.data());

        const best = scores.indexOf(Math.max(...scores));

        const confidence = Math.min(
            100,
            Math.max(0, scores[best] * 100)
        );

        const prediction = {

            trashType: labels[best],

            confidence: confidence

        };

        result.textContent =
            `${prediction.trashType}: ${prediction.confidence.toFixed(1)}%`;

        return prediction;

    } catch (error) {

        result.textContent =
            `Prediction error: ${error.message}`;

        live = false;

        console.error(error);

        return null;

    } finally {

        if (input) tf.dispose(input);

        if (output) tf.dispose(output);
    }
}


// Continuous live detection
async function liveLoop() {

    if (running) return;

    running = true;

    try {

        while (live) {

            if (video.readyState >= 2) {

                await classify(video);

            }

            await delay(500);
        }

    } finally {

        running = false;
    }
}


// Start live detection
startButton.addEventListener("click", () => {

    if (capturing) return;

    if (!model) {

        result.textContent = "Model is not ready.";

        return;
    }

    live = true;

    liveLoop();
});


// Stop live detection
stopButton.addEventListener("click", async () => {

    live = false;

    while (running) {

        await delay(50);

    }

    if (!capturing && !live) {

        result.textContent = "Live detection stopped.";

    }
});


// Capture photo and classify it
captureButton.addEventListener("click", async () => {

    if (capturing) return;

    if (video.readyState < 2) {

        result.textContent = "Camera is not ready.";

        return;
    }

    if (!model) {

        result.textContent = "Model is not ready.";

        return;
    }

    capturing = true;

    captureButton.disabled = true;

    startButton.disabled = true;

    stopButton.disabled = true;


    // Reset previous captured photo information
    window.photo_ready = false;

    window.photo_confidence = 0;

    window.photo_type = "";

    submitButton.disabled = true;

    submissionStatus.textContent = "";

    potentialPoints.textContent = "";


    // Stop live detection before capturing
    live = false;

    try {

        while (running) {

            await delay(50);

        }

        // Capture the current camera frame
        snapshot.width = video.videoWidth;

        snapshot.height = video.videoHeight;

        snapshot.getContext("2d")
            .drawImage(video, 0, 0);


        // Classify the captured photo
        const prediction = await classify(snapshot);


        if (prediction) {

            window.photo_ready = true;

            window.photo_confidence =
                prediction.confidence;

            window.photo_type =
                prediction.trashType;


            // Calculate potential points
            const points = calculatePoints(
                prediction.confidence
            );

            potentialPoints.textContent =
                `Potential Points: +${points}`;

            submissionStatus.textContent =
                "Photo ready to submit!";

            submitButton.disabled =
                !window.user_system_ready;

        }

    } catch (error) {

        result.textContent =
            `Capture error: ${error.message}`;

        console.error(error);

    } finally {

        capturing = false;

        captureButton.disabled = false;

        startButton.disabled = false;

        stopButton.disabled = false;
    }
});


// Load the local trash classification model
(async () => {

    try {

        const response = await fetch(
            "./model/metadata.json"
        );

        if (!response.ok) {

            throw new Error("Cannot load metadata.json");

        }

        const metadata = await response.json();


        // Correct the spelling error in the model labels
        labels = metadata.labels.map(label =>

            label === "Oragnic" ? "Organic" : label

        );


        // Load model and weights
        model = await tf.loadLayersModel(
            "./model/model.json"
        );


        result.textContent =
            `Model ready: ${labels.join(" / ")}`;

    } catch (error) {

        result.textContent =
            `Model loading error: ${error.message}`;

        console.error(error);
    }

})();
