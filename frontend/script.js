let mediaRecorder;
let audioChunks = [];
let recordedBlob = null;
let sessionId = null;
let isRecording = false;

// Interview timing
let interviewStartTime;
let interviewTimer;

// Silence detection
let audioContext;
let analyser;
let silenceTimer = null;

const SILENCE_THRESHOLD = 0.02;
const SILENCE_DURATION = 1500; // 1.5 sec silence
const INTERVIEW_DURATION = 5 * 60 * 1000; // 45 minutes

/* =======================
   🔊 TEXT TO SPEECH
======================= */
let availableVoices = [];

speechSynthesis.onvoiceschanged = () => {
    availableVoices = speechSynthesis.getVoices();
};

function speak(text, onEnd) {
    if (!text) return;

    speechSynthesis.cancel();

    const u = new SpeechSynthesisUtterance(text);
    u.rate = 1.05;
    u.pitch = 1.1;

    const voice =
        availableVoices.find(v => v.name.includes("Aria")) ||
        availableVoices.find(v => v.name.includes("Jenny")) ||
        availableVoices.find(v => v.lang === "en-US") ||
        availableVoices[0];

    if (voice) u.voice = voice;

    u.onend = () => {
        if (onEnd) onEnd();
    };

    speechSynthesis.speak(u);
}

/* =======================
   ▶ START INTERVIEW
======================= */
async function startInterview() {
    try {
        const res = await fetch("/start-interview", { method: "POST" });
        const data = await res.json();

        sessionId = data.session_id;
        interviewStartTime = Date.now();

        document.getElementById("question").innerText = data.question;
        document.getElementById("skill").innerText = "General";
        document.getElementById("transcript").innerText = "";

        startInterviewTimer();
        speak(data.question, startContinuousListening);
    } catch (err) {
        console.error("Start interview failed:", err);
    }
}

/* =======================
   ⏱️ INTERVIEW TIMER
======================= */
function startInterviewTimer() {
    interviewTimer = setInterval(() => {
        const elapsed = Date.now() - interviewStartTime;
        if (elapsed >= INTERVIEW_DURATION) {
            finishInterviewUI();
        }
    }, 1000);
}

function finishInterviewUI() {
    clearInterval(interviewTimer);

    if (isRecording && mediaRecorder) {
        mediaRecorder.stop();
    }

    speechSynthesis.cancel();

    document.getElementById("question").innerText =
        "Interview Completed ⏱️";
    document.getElementById("transcript").innerText =
        "Interview time completed.";

    isRecording = false;
}

/* =======================
   🎤 CONTINUOUS LISTENING
======================= */
async function startContinuousListening() {
    if (isRecording) return;

    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });

    mediaRecorder = new MediaRecorder(stream);
    audioChunks = [];
    isRecording = true;

    mediaRecorder.ondataavailable = e => {
        if (e.data.size > 0) audioChunks.push(e.data);
    };

    mediaRecorder.onstop = () => {
        recordedBlob = new Blob(audioChunks, {
            type: mediaRecorder.mimeType
        });

        isRecording = false;
        submitAutomatically();
    };

    mediaRecorder.start();

    audioContext = new AudioContext();
    analyser = audioContext.createAnalyser();

    const mic = audioContext.createMediaStreamSource(stream);
    mic.connect(analyser);

    detectSilence();
}

/* =======================
   🔇 SILENCE DETECTION
======================= */
function detectSilence() {
    const data = new Uint8Array(analyser.fftSize);

    const check = () => {
        analyser.getByteTimeDomainData(data);

        let sum = 0;
        for (let i = 0; i < data.length; i++) {
            const v = (data[i] - 128) / 128;
            sum += v * v;
        }

        const volume = Math.sqrt(sum / data.length);

        if (volume < SILENCE_THRESHOLD) {
            if (!silenceTimer) {
                silenceTimer = setTimeout(() => {
                    stopRecording();
                }, SILENCE_DURATION);
            }
        } else {
            clearTimeout(silenceTimer);
            silenceTimer = null;
        }

        if (isRecording) requestAnimationFrame(check);
    };

    check();
}

/* =======================
   ⏹ STOP RECORDING
======================= */
function stopRecording() {
    if (mediaRecorder && isRecording) {
        mediaRecorder.stop();
    }
}

/* =======================
   🚀 AUTO SUBMIT ANSWER
======================= */
async function submitAutomatically() {
    if (!recordedBlob || !sessionId) return;

    document.getElementById("transcript").innerText =
        "Processing response...";

    const formData = new FormData();
    formData.append("session_id", sessionId);
    formData.append("audio", recordedBlob, "recording.webm");

    let data;
    try {
        const res = await fetch("/answer", {
            method: "POST",
            body: formData
        });
        data = await res.json();
    } catch (err) {
        console.error("Backend error:", err);
        document.getElementById("transcript").innerText =
            "Server error. Please try again.";
        return;
    }

    recordedBlob = null; // ✅ reset early

    /* ---------- INTERVIEW END ---------- */
    if (data.end) {
        clearInterval(interviewTimer);

        document.getElementById("question").innerText =
            "Interview Completed ✅";
        document.getElementById("transcript").innerText =
            "Your interview report is ready.";

        if (data.report) renderCharts(data.report);
        if (data.pdf) showPDF(data.pdf);

        return;
    }

    /* ---------- SAFETY CHECK ---------- */
    if (!data.next_question) {
        console.error("Invalid backend response:", data);
        return;
    }

    document.getElementById("skill").innerText =
        data.skill ? "Skill: " + data.skill : "";

    document.getElementById("question").innerText =
        data.next_question;

    document.getElementById("transcript").innerText =
        data.transcript ? "You said: " + data.transcript : "";

    speak(data.next_question, startContinuousListening);
}

/* =======================
   📊 PLACEHOLDERS (SAFE)
======================= */
/* =======================
   📊 RENDER CHARTS & PDF
======================= */

function renderCharts(report) {
    // 1. Unhide the report section
    const reportSection = document.getElementById("reportSection");
    reportSection.style.display = "block";

    // 2. Prepare Data
    // report.radar.values comes from backend [tech, fluency, confidence]
    const radarData = report.radar.values; 
    const radarLabels = report.radar.labels; 

    // 3. Draw Radar Chart
    const ctxRadar = document.getElementById('radarChart').getContext('2d');
    new Chart(ctxRadar, {
        type: 'radar',
        data: {
            labels: radarLabels,
            datasets: [{
                label: 'Candidate Score',
                data: radarData,
                backgroundColor: 'rgba(54, 162, 235, 0.2)',
                borderColor: 'rgba(54, 162, 235, 1)',
                pointBackgroundColor: 'rgba(54, 162, 235, 1)',
                borderWidth: 2
            }]
        },
        options: {
            scales: {
                r: {
                    angleLines: { display: false },
                    suggestedMin: 0,
                    suggestedMax: 100
                }
            }
        }
    });

    // 4. Draw Bar Chart (Breakdown)
    const ctxBar = document.getElementById('barChart').getContext('2d');
    new Chart(ctxBar, {
        type: 'bar',
        data: {
            labels: ['Technical', 'Fluency', 'Confidence'],
            datasets: [{
                label: 'Score out of 100',
                data: [
                    report.scores.technical,
                    report.scores.fluency,
                    report.scores.confidence
                ],
                backgroundColor: [
                    'rgba(255, 99, 132, 0.6)',
                    'rgba(75, 192, 192, 0.6)',
                    'rgba(255, 206, 86, 0.6)'
                ],
                borderColor: [
                    'rgba(255, 99, 132, 1)',
                    'rgba(75, 192, 192, 1)',
                    'rgba(255, 206, 86, 1)'
                ],
                borderWidth: 1
            }]
        },
        options: {
            scales: {
                y: { beginAtZero: true, max: 100 }
            }
        }
    });
}

function showPDF(pdfFilename) {
    const pdfContainer = document.getElementById("pdfLink");
    
    // Create a download button pointing to the new Python route
    pdfContainer.innerHTML = `
        <a href="/download_report/${pdfFilename}" 
           target="_blank" 
           style="background-color: #4CAF50; color: white; padding: 10px 20px; text-decoration: none; border-radius: 5px; font-weight: bold;">
           📥 Download Interview PDF
        </a>
    `;
    
    console.log("PDF generated:", pdfFilename);
}


