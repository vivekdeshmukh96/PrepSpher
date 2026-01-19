import os
import uuid
import tempfile
import random

from flask import Flask, request, jsonify
from flask_cors import CORS
from pydub import AudioSegment
import whisper
from interview_engine import normalize_topic
from flask import send_file  # <--- Added send_file
from evaluation import (
    calculate_fluency,
    calculate_confidence,
    ai_check_answer,
    calculate_final_score
)
from report import build_report, generate_pdf

from interview_engine import (
    detect_topics,
    extract_skills_from_intro,
    get_next_question,
    get_next_skill,
    count_filler_words,
    make_human_question
)

from skill_tree import SKILL_QUESTION_TREE


# ---------------- CONFIG ----------------
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FFMPEG_PATH = os.path.join(BASE_DIR, "ffmpeg", "bin", "ffmpeg.exe")

os.environ["FFMPEG_BINARY"] = FFMPEG_PATH
os.environ["PATH"] += os.pathsep + os.path.dirname(FFMPEG_PATH)
AudioSegment.converter = FFMPEG_PATH

# ---------------- APP ----------------
app = Flask(__name__, static_folder="../frontend", static_url_path="")
CORS(app)

# Load Whisper once
whisper_model = whisper.load_model("base")

INTERVIEW_SESSIONS = {}

# ---------------- ROUTES ----------------

@app.route("/")
def ui():
    return app.send_static_file("index.html")

@app.route("/start-interview", methods=["POST"])
def start_interview():
    session_id = str(uuid.uuid4())

    INTERVIEW_SESSIONS[session_id] = {
        "current_skill": None,
        "primary_skill": None,
        "mentioned_skills": [],
        "skill_queue": [],
        "questions_on_current_skill": 0,
        "completed_skills": set(),
        "asked": [],
        "last_question": "Tell me about yourself",
        "filler_counts": [],

        # 🔥 NEW
        "active_topic": None,
        "topic_question_count": 0,
        "responses": []
    }

    return jsonify({
        "session_id": session_id,
        "question": "Tell me about yourself"
    })

@app.route("/answer", methods=["POST"])
def answer():
    try:
        session_id = request.form.get("session_id")
        audio_file = request.files.get("audio")

        if not session_id or not audio_file:
            return jsonify({"error": "Missing session_id or audio"}), 400

        if session_id not in INTERVIEW_SESSIONS:
            return jsonify({"error": "Invalid session"}), 400

        session = INTERVIEW_SESSIONS[session_id]

        # ---------------- SAVE AUDIO ----------------
        temp_webm = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4()}.webm")
        temp_wav = os.path.join(tempfile.gettempdir(), f"{uuid.uuid4()}.wav")

        audio_file.save(temp_webm)

        audio = AudioSegment.from_file(temp_webm)
        audio = audio.set_channels(1).set_frame_rate(16000)

        if len(audio) < 300:
            os.remove(temp_webm)
            return jsonify({"error": "Audio too short"}), 400

        audio.export(temp_wav, format="wav")
        os.remove(temp_webm)

        # ---------------- TRANSCRIBE ----------------
        result = whisper_model.transcribe(
            temp_wav,
            language="en",
            fp16=False,
            no_speech_threshold=0.6,
            logprob_threshold=-1.0
        )
        os.remove(temp_wav)

        transcript = result.get("text", "").strip()
        if not transcript:
            return jsonify({"error": "No speech detected"}), 400

        # ---------------- METRICS (SAFE ORDER) ----------------
        duration_sec = len(audio) / 1000

        filler_count = count_filler_words(transcript)
        session["filler_counts"].append(filler_count)

        fluency = calculate_fluency(transcript, filler_count, duration_sec)
        confidence = calculate_confidence(transcript)

        ai_eval = ai_check_answer(session["last_question"], transcript)

        final_score = calculate_final_score(
            ai_eval["technical_score"],
            ai_eval["depth_score"],
            fluency,
            confidence
        )

        session.setdefault("evaluations", []).append({
            "question": session["last_question"],
            "transcript": transcript,
            "technical": ai_eval["technical_score"],
            "depth": ai_eval["depth_score"],
            "fluency": fluency,
            "confidence": confidence,
            "final": final_score,
            "feedback": ai_eval
        })

        # ---------------- QUESTION TRACKING ----------------
       # ---------------- QUESTION TRACKING ----------------
        if session["last_question"]:
            session["asked"].append(session["last_question"])
            
        raw_topics = detect_topics(transcript)
        
        # FIX 1: Normalize topics
        current_detected_topics = [normalize_topic(t) for t in raw_topics]

        if current_detected_topics:
            # FIX 2: Sort by length (descending) so "encapsulation" > "oop"
            current_detected_topics.sort(key=len, reverse=True)
            best_new_topic = current_detected_topics[0]

            # FIX 3: Switch topic if it's new, OR if we don't have one yet
            if session["active_topic"] != best_new_topic:
                session["active_topic"] = best_new_topic
                session["topic_question_count"] = 0  # Reset counter for new deep dive

        # ---------------- INTRO HANDLING ----------------
        if session["last_question"] == "Tell me about yourself":
            skills = extract_skills_from_intro(transcript)

            if skills:
                session["mentioned_skills"] = skills
                session["primary_skill"] = skills[0]
                session["skill_queue"] = skills[1:]
                session["current_skill"] = skills[0]
            else:
                session["current_skill"] = list(SKILL_QUESTION_TREE.keys())[0]

            session["questions_on_current_skill"] = 0

        # ---------------- NEXT QUESTION LOGIC ----------------
        next_q = None
        if session["active_topic"]:
            topic = session["active_topic"]
            
            # 🔥 SPECIAL CASE: OOPS
            if topic == "oops":
                next_q = get_next_question(
                    session["current_skill"],
                    ["oops"],
                    session["asked"]
                )
            else:
                next_q = get_next_question(
                    session["current_skill"],
                    [topic],
                    session["asked"]
                )
    
            session["topic_question_count"] += 1
    
            if session["topic_question_count"] >= 3:
                session["active_topic"] = None
                session["topic_question_count"] = 0
        else:
            # Fallback for when no active topic is found
            next_q = get_next_question(
                session["current_skill"],
                [],
                session["asked"]
            )

        session["questions_on_current_skill"] += 1
      
        # ---------------- SKILL SWITCH ----------------
        if session["questions_on_current_skill"] >= 4 and session["skill_queue"]:
            session["current_skill"] = random.choice(session["skill_queue"])
            session["skill_queue"].remove(session["current_skill"])
            session["questions_on_current_skill"] = 0
            session["asked"] = []
            next_q = get_next_question(
                session["current_skill"],
                [],
                session["asked"]
            )

        # ---------------- END INTERVIEW ----------------
        # ---------------- END INTERVIEW (ONLY WHEN NO QUESTIONS LEFT) ----------------
        if not next_q:
            report = build_report(session)
            pdf_path = generate_pdf(report)
        
            return jsonify({
                "end": True,
                "report": report,
                "pdf": pdf_path
            })

        # ---------------- FINAL RESPONSE ----------------
        session["last_question"] = next_q
        human_q = make_human_question(next_q)

        return jsonify({
            "transcript": transcript,
            "next_question": human_q,
            "skill": session["current_skill"],
            "filler_words": filler_count
        })

    except Exception as e:
        print("ERROR:", str(e))
        return jsonify({"error": "Internal server error"}), 500
    
@app.route("/download_report/<path:filename>")
def download_report(filename):
    try:
        return send_file(filename, as_attachment=True)
    except Exception as e:
        return str(e), 404

if __name__ == "__main__":
    app.run(debug=True)