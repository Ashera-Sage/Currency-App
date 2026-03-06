let video;
let interval;
let lastSpeech = "";

function startCamera(){

    video = document.getElementById("video");

    document.getElementById("screen").style.display="none";
    video.style.display="block";

    navigator.mediaDevices.getUserMedia({
        video: { facingMode: { ideal: "environment" } }
    })
    .then(stream => {
        video.srcObject = stream;

        if (!interval) {
            interval = setInterval(captureFrame, 3000);
        }
    });
}

function captureFrame(){

    if (!video.videoWidth) return;

    let canvas = document.createElement("canvas");
    canvas.width = video.videoWidth;
    canvas.height = video.videoHeight;

    let ctx = canvas.getContext("2d");
    ctx.drawImage(video, 0, 0);

    let image = canvas.toDataURL("image/jpeg");

    fetch("/predict", {
        method: "POST",
        body: JSON.stringify({image: image}),
        headers: {"Content-Type": "application/json"}
    })
    .then(response => response.json())
    .then(data => {

        // 🔥 ONLY SPEAK IF NEW TEXT
        if(data.speech && data.speech !== lastSpeech){

            lastSpeech = data.speech;
            speak(data.speech);
        }
    });
}

function speak(text){

    speechSynthesis.cancel();

    const utterance = new SpeechSynthesisUtterance(text);

    utterance.rate = 0.95;
    utterance.pitch = 1;

    speechSynthesis.speak(utterance);
}