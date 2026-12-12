import json
import os
import re
import streamlit as st
import streamlit.components.v1 as components
from groq import Groq

st.set_page_config(page_title="Quiz Master", page_icon="🎮", layout="wide")

# ---------- AI QUESTION GENERATION ----------
def get_groq_client():
    api_key = st.secrets.get("GROQ_API_KEY", os.getenv("GROQ_API_KEY", ""))
    if not api_key:
        raise RuntimeError("GROQ_API_KEY nahi mila. Streamlit Cloud → App settings → Secrets mein key add karein.")
    return Groq(api_key=api_key)

def parse_json_response(content):
    content = content.strip()
    content = re.sub(r"^```(?:json)?\s*", "", content)
    content = re.sub(r"\s*```$", "", content)
    return json.loads(content)

def generate_mcqs(subject, topic, difficulty, count, language):
    client = get_groq_client()
    prompt = f"""
Create exactly {count} original multiple-choice quiz questions.
Subject/course: {subject}
Specific topic: {topic or "Choose useful core topics from this subject"}
Difficulty: {difficulty}
Language: {language}
Return ONLY valid JSON in this exact structure:
{{
  "questions": [
    {{
      "question": "question text",
      "options": ["option A", "option B", "option C", "option D"],
      "answer": "exactly one option text",
      "explanation": "short helpful explanation"
    }}
  ]
}}
Rules: exactly four distinct options; answer must exactly match one option; explanations should be accurate, age-appropriate and concise. Do not include markdown.
"""
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": "You create accurate educational quizzes and follow the requested JSON format exactly."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.4,
        response_format={"type": "json_object"},
    )
    data = parse_json_response(response.choices[0].message.content)
    questions = data.get("questions", [])
    if len(questions) != count:
        raise ValueError(f"AI ne {len(questions)} questions banaye; {count} chahiye thay. Dobara Generate karein.")
    clean = []
    for q in questions:
        opts = q.get("options", [])
        answer = str(q.get("answer", "")).strip()
        if not isinstance(opts, list) or len(opts) != 4 or answer not in [str(x).strip() for x in opts]:
            raise ValueError("AI response ka question format theek nahi tha. Dobara Generate karein.")
        clean.append({
            "question": str(q.get("question", "")).strip(),
            "options": [str(x).strip() for x in opts],
            "answer": answer,
            "explanation": str(q.get("explanation", "")).strip()
        })
    return clean

def generate_subjective(subject, topic, difficulty, count, language):
    client = get_groq_client()
    prompt = f"""
Create exactly {count} short-answer / written-response questions.
Subject/course: {subject}
Topic: {topic or "Choose useful core topics from this subject"}
Difficulty: {difficulty}
Language: {language}
Return ONLY valid JSON:
{{"questions":[{{"question":"...","sample_answer":"...","key_points":["...","..."]}}]}}
Questions must be age-appropriate, clear and educational. No multiple-choice options.
"""
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": "You create accurate educational written-answer practice questions."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.4,
        response_format={"type": "json_object"},
    )
    data = parse_json_response(response.choices[0].message.content)
    questions = data.get("questions", [])
    if len(questions) != count:
        raise ValueError(f"AI ne {len(questions)} questions banaye; {count} chahiye thay. Dobara Generate karein.")
    return questions

def check_written_answer(question, sample_answer, student_answer, language):
    client = get_groq_client()
    prompt = f"""
Evaluate this learner's written answer fairly and constructively.
Question: {question}
Reference answer: {sample_answer}
Learner answer: {student_answer}
Feedback language: {language}
Return ONLY JSON:
{{"score_out_of_5": 0, "feedback": "...", "improvement": "..."}}
Give a score from 0 to 5 based on correctness and relevant ideas. Accept valid wording different from the reference answer. Be encouraging and explain missing ideas briefly.
"""
    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "system", "content": "You are a fair, supportive educational answer checker."},
            {"role": "user", "content": prompt}
        ],
        temperature=0.2,
        response_format={"type": "json_object"},
    )
    result = parse_json_response(response.choices[0].message.content)
    result["score_out_of_5"] = max(0, min(5, int(result.get("score_out_of_5", 0))))
    return result

# ---------- SESSION STATE ----------
defaults = {
    "generated_mcqs": None,
    "subjective_questions": None,
    "subjective_index": 0,
    "subjective_results": {},
    "mode": "MCQs (Objective)",
}
for key, value in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = value

st.markdown("""
<style>
.stApp { background: linear-gradient(135deg,#f4f0ff,#fff0f8); }
.block-container { max-width: 1100px; padding-top: 1.5rem; }
h1, h2, h3 { color:#5b49a0; }
div.stButton > button {
  background:#8b6feb;color:white;border:0;border-radius:12px;
  font-weight:700;padding:.55rem 1.1rem;
}
div.stButton > button:hover { background:#7256d0;color:white; }
div[data-testid="stForm"] { background:#fff;border:1px solid #e8defb;border-radius:18px;padding:18px; }
</style>
""", unsafe_allow_html=True)

st.title("✦ QUIZ MASTER ✦")
st.caption("AI-powered learning • Choose your subject, topic and question style")

with st.container(border=True):
    st.subheader("⚙️ Create Your Quiz")
    col1, col2 = st.columns(2)
    with col1:
        subject_choice = st.selectbox(
            "Subject / Course",
            ["General Knowledge", "Mathematics", "Science", "English", "Computer Science", "Python Programming", "History", "Geography", "Other"]
        )
        topic = st.text_input("Specific topic (optional)", placeholder="e.g. Fractions, Python loops, Solar system")
        if subject_choice == "Other":
            subject = st.text_input("Enter your subject/course")
        else:
            subject = subject_choice
    with col2:
        mode = st.selectbox("Question type", ["MCQs (Objective)", "Subjective (Written answers)"])
        difficulty = st.selectbox("Difficulty", ["Easy", "Medium", "Hard"])
        count = st.selectbox("Number of questions", [5, 10, 15, 20], index=1)
        language = st.selectbox("Question language", ["English", "Urdu"])

    if st.button("✨ Generate AI Quiz", use_container_width=True):
        if subject_choice == "Other" and not subject.strip():
            st.warning("Pehle apna subject enter karein.")
        else:
            try:
                with st.spinner("AI aapke liye questions bana raha hai..."):
                    if mode == "MCQs (Objective)":
                        st.session_state.generated_mcqs = generate_mcqs(subject, topic, difficulty, count, language)
                        st.session_state.subjective_questions = None
                    else:
                        st.session_state.subjective_questions = generate_subjective(subject, topic, difficulty, count, language)
                        st.session_state.generated_mcqs = None
                        st.session_state.subjective_index = 0
                        st.session_state.subjective_results = {}
                    st.session_state.mode = mode
                st.success("Aapka quiz tayyar hai!")
            except Exception as e:
                st.error(f"Quiz generate nahi ho saka: {e}")

# ---------- SUBJECTIVE MODE ----------
if st.session_state.mode == "Subjective (Written answers)" and st.session_state.subjective_questions:
    qs = st.session_state.subjective_questions
    idx = st.session_state.subjective_index
    st.divider()
    st.subheader(f"📝 Written Quiz — Question {idx + 1} / {len(qs)}")
    q = qs[idx]
    st.markdown(f"### {q.get('question', '')}")
    answer_key = f"written_answer_{idx}"
    st.text_area("Your answer", key=answer_key, height=140, placeholder="Apna jawab yahan likhein...")
    if st.button("Check My Answer", key=f"check_{idx}"):
        student_answer = st.session_state.get(answer_key, "").strip()
        if not student_answer:
            st.warning("Pehle apna answer likhein.")
        else:
            try:
                with st.spinner("AI aapka answer check kar raha hai..."):
                    result = check_written_answer(
                        q.get("question", ""),
                        q.get("sample_answer", ""),
                        student_answer,
                        "Urdu" if language == "Urdu" else "English"
                    )
                st.session_state.subjective_results[idx] = result
            except Exception as e:
                st.error(f"Answer check nahi ho saka: {e}")
    if idx in st.session_state.subjective_results:
        result = st.session_state.subjective_results[idx]
        st.metric("AI score", f"{result['score_out_of_5']} / 5")
        st.info(result.get("feedback", ""))
        if result.get("improvement"):
            st.caption("How to improve: " + result["improvement"])
    nav1, nav2, nav3 = st.columns([1, 2, 1])
    with nav1:
        if st.button("← Previous", disabled=idx == 0):
            st.session_state.subjective_index -= 1
            st.rerun()
    with nav3:
        if st.button("Next →", disabled=idx >= len(qs) - 1):
            st.session_state.subjective_index += 1
            st.rerun()
    if len(st.session_state.subjective_results) == len(qs):
        total = sum(x["score_out_of_5"] for x in st.session_state.subjective_results.values())
        st.success(f"Completed! Total AI score: {total} / {len(qs) * 5}")
        with st.expander("View sample answers"):
            for n, item in enumerate(qs, 1):
                st.markdown(f"**{n}. {item.get('question','')}**")
                st.write(item.get("sample_answer", ""))

# ---------- MCQ MODE ----------
elif st.session_state.mode == "MCQs (Objective)" and st.session_state.generated_mcqs:
    questions_json = json.dumps(st.session_state.generated_mcqs, ensure_ascii=False).replace("</", "<\\/")
    GAME = r"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* { box-sizing:border-box; }
body { margin:0;font-family:"Segoe UI",Arial,sans-serif;background:linear-gradient(135deg,#e0d8ff,#fadcf0);color:#241b3d; }
#game { width:100%;max-width:1000px;min-height:700px;margin:auto;padding:22px;position:relative;overflow:hidden;background:linear-gradient(145deg,#e0d8ff,#fadcf0); }
.decor { position:absolute;border-radius:50%;background:rgba(255,255,255,.55);pointer-events:none; }
.d1 { width:125px;height:125px;top:25px;left:-45px; }.d2 { width:180px;height:180px;bottom:-80px;right:-55px;background:#ffe8f5; }.d3 { width:70px;height:70px;top:35px;right:35px;background:#d7cdff; }
.screen { display:none;position:relative;z-index:1; }.screen.active { display:block; }
.card { background:white;border-radius:30px;box-shadow:0 12px 35px rgba(91,73,160,.13);border:1px solid rgba(255,255,255,.9); }
.home-card { max-width:620px;min-height:535px;margin:35px auto 0;padding:55px 30px;text-align:center;background:#faf7ff; }
h1 { font-size:clamp(35px,6vw,54px);color:#5b49a0;margin:35px 0 12px;font-weight:900; }
.subtitle { color:#514568;font-size:20px;font-weight:650; }.stars { font-size:42px;margin:35px 0;color:#ffb6d6; }
.btn { border:0;border-radius:17px;padding:17px 30px;background:#8b6feb;color:white;font-size:20px;font-weight:800;cursor:pointer;box-shadow:0 6px 0 #b7a7e1;transition:.15s; }
.btn:hover { filter:brightness(1.08);transform:translateY(-2px); }.play { width:min(300px,90%); }.small { font-size:15px;color:#514568;font-weight:650;margin-top:32px; }
.topline { display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;font-weight:900;color:#39286f;padding:8px 4px;text-shadow:0 1px 0 rgba(255,255,255,.8); }
.sound { border:1px solid #d9d0f4;border-radius:12px;background:white;color:#5b49a0;padding:9px 13px;cursor:pointer;font-weight:700; }
.progress { height:12px;background:#e1dbf5;border-radius:20px;overflow:hidden;margin:15px 0 28px; }#progressFill { height:100%;width:10%;background:#8b6feb;border-radius:20px;transition:width .3s; }
.question-area { display:flex;align-items:center;justify-content:space-between;gap:20px;margin:10px 0 25px; }
.question-card { flex:1;min-height:125px;display:flex;align-items:center;justify-content:center;text-align:center;padding:22px;font-size:clamp(21px,3vw,30px);font-weight:900;line-height:1.35;color:#211638;background:#ffffff;border:2px solid #c9b9f0;text-shadow:none; }
.timer { flex:0 0 105px;height:105px;border-radius:50%;background:#e1dbf5;display:grid;place-items:center;position:relative; }
.timer svg { position:absolute;width:105px;height:105px;transform:rotate(-90deg); }.timer circle { fill:none;stroke:#5591f5;stroke-width:8;stroke-linecap:round;stroke-dasharray:276.46;stroke-dashoffset:0;transition:stroke-dashoffset .15s linear; }
#seconds { font-size:35px;font-weight:900;color:#5b49a0;z-index:1; }
.options { display:grid;grid-template-columns:1fr 1fr;gap:18px; }.option { min-height:75px;padding:15px;border-radius:18px;border:2px solid #b9a9e8;background:#ffffff;color:#211638;font-size:19px;font-weight:850;cursor:pointer;box-shadow:0 5px 0 #cfc2ed;text-shadow:none; }
.option:hover:not(:disabled) { background:#eee8ff;border-color:#8b6feb;transform:translateY(-2px); }
.option:focus-visible, .btn:focus-visible, .sound:focus-visible {
  outline:3px solid #24134f;outline-offset:3px;
}
.question-card, .option, .subtitle, .small, .explanation, .topline {
  -webkit-font-smoothing:antialiased;
  text-rendering:optimizeLegibility;
}.option:disabled { cursor:default;opacity:1; }
.option.correct { background:#5591f5;border-color:#5591f5;color:white;box-shadow:0 5px 0 #3972d0; }.option.wrong { background:#ef5b73;border-color:#ef5b73;color:white;box-shadow:0 5px 0 #c9435a; }
.feedback { min-height:38px;text-align:center;font-size:20px;font-weight:800;margin:20px 0 8px; }.explanation { text-align:center;color:#403454;font-size:16px;font-weight:650;min-height:25px; }.next-wrap { text-align:center;margin:18px 0 0; }.next-wrap .btn { min-width:230px; }
.result-card { max-width:600px;margin:35px auto 0;padding:45px 25px;text-align:center; }.result-card h2 { color:#5b49a0;font-size:clamp(30px,5vw,45px); }
.score { font-size:65px;color:#8b6feb;font-weight:900;margin:10px; }.result-stars { color:#ffcd5f;font-size:36px;margin:15px; }.result-message { font-size:20px;margin:20px;color:#302344;font-weight:700; }
.result-buttons { display:flex;justify-content:center;gap:15px;flex-wrap:wrap; }.exit { background:#5591f5;box-shadow:0 6px 0 #3972d0; }
@media(max-width:650px) { #game { padding:13px;min-height:700px; }.home-card { margin:15px auto;padding:35px 15px;min-height:510px; }.question-area { align-items:center; }.question-card { min-height:115px;padding:15px; }.timer { flex-basis:78px;height:78px; }.timer svg { width:78px;height:78px; }#seconds { font-size:28px; }.options { grid-template-columns:1fr;gap:13px; }.option { min-height:60px;font-size:17px; }.topline { font-size:14px; } }
</style>
</head>
<body>
<div id="game"><div class="decor d1"></div><div class="decor d2"></div><div class="decor d3"></div>
<section id="home" class="screen active"><div class="card home-card"><h1>✦ QUIZ MASTER ✦</h1><div class="subtitle">Let's make learning fun!</div><div class="stars">★　✦　★</div><button class="btn play" onclick="startGame()">PLAY ▶</button><div class="small" id="homeCount"></div></div></section>
<section id="quiz" class="screen"><div class="topline"><span>✦ QUIZ MASTER</span><span id="questionNumber"></span><button class="sound" id="soundButton" onclick="toggleSound()">🔊 Sound ON</button></div>
<div class="progress"><div id="progressFill"></div></div><div class="question-area"><div class="card question-card" id="questionText"></div><div class="timer"><svg viewBox="0 0 100 100"><circle id="timerRing" cx="50" cy="50" r="44"></circle></svg><span id="seconds">10</span></div></div>
<div class="options" id="options"></div><div class="feedback" id="feedback"></div><div class="explanation" id="explanation"></div><div class="next-wrap" id="nextWrap"></div></section>
<section id="result" class="screen"><div class="card result-card"><h2>QUIZ COMPLETED!</h2><div class="result-stars">★　★　★</div><div style="color:#877da0;font-weight:800;">YOUR SCORE</div><div class="score" id="finalScore">0 / 0</div><div class="result-message" id="resultMessage"></div><div class="result-buttons"><button class="btn" onclick="startGame()">PLAY AGAIN ↻</button><button class="btn exit" onclick="showScreen('home')">HOME</button></div></div></section>
</div>
<script>
const originalQuestions = __QUESTIONS__;
let questions=[], index=0, score=0, selected=null, started=0, timer=null, soundOn=true, audio=null, musicTimer=null, lastTick=-1;
function showScreen(id){stopTimer();document.querySelectorAll(".screen").forEach(s=>s.classList.remove("active"));document.getElementById(id).classList.add("active");if(id==="home")stopMusic();}
function initAudio(){if(!audio){const AC=window.AudioContext||window.webkitAudioContext;if(AC)audio=new AC();}if(audio&&audio.state==="suspended")audio.resume();}
function tone(freq,duration=.09,volume=.08){if(!soundOn)return;initAudio();if(!audio)return;const osc=audio.createOscillator(),gain=audio.createGain();osc.type="sine";osc.frequency.value=freq;gain.gain.setValueAtTime(volume,audio.currentTime);gain.gain.exponentialRampToValueAtTime(.001,audio.currentTime+duration);osc.connect(gain);gain.connect(audio.destination);osc.start();osc.stop(audio.currentTime+duration);}
function startMusic(){stopMusic();if(!soundOn)return;const notes=[392,494,587,494,440,523,659,523];let n=0;musicTimer=setInterval(()=>{if(soundOn&&audio)tone(notes[n++%notes.length],.28,.018);},350);}
function stopMusic(){if(musicTimer)clearInterval(musicTimer);musicTimer=null;}
function toggleSound(){soundOn=!soundOn;document.getElementById("soundButton").textContent=soundOn?"🔊 Sound ON":"🔇 Sound OFF";if(soundOn){initAudio();startMusic();tone(660,.15);}else stopMusic();}
function stopTimer(){if(timer)clearInterval(timer);timer=null;}
function startGame(){initAudio();stopTimer();stopMusic();questions=originalQuestions.map(q=>({...q,options:[...q.options]}));for(let i=questions.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[questions[i],questions[j]]=[questions[j],questions[i]];}index=0;score=0;selected=null;lastTick=-1;document.getElementById("homeCount").textContent=questions.length+" QUESTIONS • 10 SECONDS EACH";showScreen("quiz");if(soundOn)startMusic();renderQuestion();}
function renderQuestion(){stopTimer();selected=null;const q=questions[index];document.getElementById("questionNumber").textContent="QUESTION "+(index+1)+" / "+questions.length;document.getElementById("progressFill").style.width=((index+1)/questions.length*100)+"%";document.getElementById("questionText").textContent=q.question;document.getElementById("feedback").textContent="";document.getElementById("explanation").textContent="";document.getElementById("nextWrap").innerHTML="";document.getElementById("seconds").textContent="10";document.getElementById("timerRing").style.stroke="#5591f5";document.getElementById("timerRing").style.strokeDashoffset="0";const c=document.getElementById("options");c.innerHTML="";q.options.forEach((o,i)=>{const b=document.createElement("button");b.className="option";b.textContent=String.fromCharCode(65+i)+".  "+o;b.onclick=()=>chooseAnswer(o);c.appendChild(b);});started=Date.now();lastTick=-1;timer=setInterval(updateTimer,100);}
function updateTimer(){if(selected!==null)return;const elapsed=(Date.now()-started)/1000,left=Math.max(0,10-elapsed),shown=Math.ceil(left);document.getElementById("seconds").textContent=shown;document.getElementById("timerRing").style.strokeDashoffset=(276.46*(1-left/10)).toString();document.getElementById("timerRing").style.stroke=left<=3?"#ef5b73":"#5591f5";if(shown!==lastTick){lastTick=shown;if(shown>0)tone(750,.07,.045);}if(left<=0)chooseAnswer(null);}
function chooseAnswer(option){if(selected!==null)return;selected=option;stopTimer();const q=questions[index],buttons=document.querySelectorAll(".option");buttons.forEach((b,i)=>{const a=q.options[i];b.disabled=true;if(a===q.answer)b.classList.add("correct");if(option!==null&&a===option&&a!==q.answer)b.classList.add("wrong");});const f=document.getElementById("feedback");if(option===q.answer){score++;f.textContent="★ Wonderful! Correct Answer!";f.style.color="#39a87c";tone(950,.25,.12);setTimeout(()=>tone(1250,.22,.09),130);}else if(option===null){f.textContent="⏰ Time's up!";f.style.color="#ef5b73";tone(280,.28,.12);}else{f.textContent="Not quite! Keep learning!";f.style.color="#ef5b73";tone(280,.25,.12);}document.getElementById("explanation").textContent=q.explanation;document.getElementById("nextWrap").innerHTML='<button class="btn" onclick="nextQuestion()">NEXT →</button>';}
function nextQuestion(){index++;if(index>=questions.length)finishGame();else renderQuestion();}
function finishGame(){stopTimer();stopMusic();showScreen("result");document.getElementById("finalScore").textContent=score+" / "+questions.length;document.getElementById("resultMessage").textContent=score>=Math.ceil(questions.length*.8)?"Amazing performance! 🏆":score>=Math.ceil(questions.length*.5)?"Great effort! Keep going!":"Good try! Practice makes progress!";}
document.getElementById("homeCount").textContent=originalQuestions.length+" QUESTIONS • 10 SECONDS EACH";
</script></body></html>
"""
    GAME = GAME.replace("__QUESTIONS__", questions_json)
    components.html(GAME, height=735, scrolling=True)

else:
    st.info("Apna subject, topic aur settings select karke **Generate AI Quiz** par click karein.")
    st.caption("MCQs mode mein timed game, score, sounds aur explanations milengi. Subjective mode mein AI written answers check karegi.")
