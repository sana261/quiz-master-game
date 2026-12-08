
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Quiz Master", page_icon="🎮", layout="wide")

GAME = r"""
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
* { box-sizing:border-box; }
body {
    margin:0;
    font-family:"Segoe UI",Arial,sans-serif;
    background:linear-gradient(135deg,#e0d8ff,#fadcF0);
    color:#413964;
}
#game {
    width:100%;
    max-width:1000px;
    min-height:700px;
    margin:auto;
    padding:22px;
    position:relative;
    overflow:hidden;
    background:linear-gradient(145deg,#e0d8ff,#fadcF0);
}
.decor {
    position:absolute;
    border-radius:50%;
    background:rgba(255,255,255,.55);
    pointer-events:none;
}
.d1 { width:125px;height:125px;top:25px;left:-45px; }
.d2 { width:180px;height:180px;bottom:-80px;right:-55px;background:#ffe8f5; }
.d3 { width:70px;height:70px;top:35px;right:35px;background:#d7cdff; }
.screen { display:none; position:relative; z-index:1; }
.screen.active { display:block; }
.card {
    background:white;
    border-radius:30px;
    box-shadow:0 12px 35px rgba(91,73,160,.13);
    border:1px solid rgba(255,255,255,.9);
}
.home-card {
    max-width:620px;
    min-height:535px;
    margin:35px auto 0;
    padding:55px 30px;
    text-align:center;
    background:#faf7ff;
}
h1 {
    font-size:clamp(35px,6vw,54px);
    color:#5b49a0;
    margin:35px 0 12px;
    font-weight:900;
}
.subtitle { color:#877da0;font-size:20px; }
.stars { font-size:42px;margin:35px 0;color:#ffb6d6; }
.btn {
    border:0;
    border-radius:17px;
    padding:17px 30px;
    background:#8b6feb;
    color:white;
    font-size:20px;
    font-weight:800;
    cursor:pointer;
    box-shadow:0 6px 0 #b7a7e1;
    transition:.15s;
}
.btn:hover { filter:brightness(1.08); transform:translateY(-2px); }
.play { width:min(300px,90%); }
.small { font-size:15px;color:#877da0;margin-top:32px; }
.topline {
    display:flex;
    justify-content:space-between;
    align-items:center;
    gap:12px;
    flex-wrap:wrap;
    font-weight:800;
    color:#5b49a0;
    padding:8px 4px;
}
.sound {
    border:1px solid #d9d0f4;
    border-radius:12px;
    background:white;
    color:#5b49a0;
    padding:9px 13px;
    cursor:pointer;
    font-weight:700;
}
.progress {
    height:12px;
    background:#e1dbf5;
    border-radius:20px;
    overflow:hidden;
    margin:15px 0 28px;
}
#progressFill {
    height:100%;
    width:10%;
    background:#8b6feb;
    border-radius:20px;
    transition:width .3s;
}
.question-area {
    display:flex;
    align-items:center;
    justify-content:space-between;
    gap:20px;
    margin:10px 0 25px;
}
.question-card {
    flex:1;
    min-height:125px;
    display:flex;
    align-items:center;
    justify-content:center;
    text-align:center;
    padding:22px;
    font-size:clamp(21px,3vw,30px);
    font-weight:800;
    line-height:1.35;
}
.timer {
    flex:0 0 105px;
    height:105px;
    border-radius:50%;
    background:#e1dbf5;
    display:grid;
    place-items:center;
    position:relative;
}
.timer svg {
    position:absolute;
    width:105px;height:105px;
    transform:rotate(-90deg);
}
.timer circle {
    fill:none;
    stroke:#5591f5;
    stroke-width:8;
    stroke-linecap:round;
    stroke-dasharray:276.46;
    stroke-dashoffset:0;
    transition:stroke-dashoffset .15s linear;
}
#seconds {
    font-size:35px;
    font-weight:900;
    color:#5b49a0;
    z-index:1;
}
.options {
    display:grid;
    grid-template-columns:1fr 1fr;
    gap:18px;
}
.option {
    min-height:75px;
    padding:15px;
    border-radius:18px;
    border:2px solid #dcd3f7;
    background:#f2efff;
    color:#413964;
    font-size:19px;
    font-weight:750;
    cursor:pointer;
    box-shadow:0 5px 0 #d7cfee;
}
.option:hover:not(:disabled) {
    background:#e8e1ff;
    transform:translateY(-2px);
}
.option:disabled { cursor:default;opacity:1; }
.option.correct {
    background:#5591f5;
    border-color:#5591f5;
    color:white;
    box-shadow:0 5px 0 #3972d0;
}
.option.wrong {
    background:#ef5b73;
    border-color:#ef5b73;
    color:white;
    box-shadow:0 5px 0 #c9435a;
}
.feedback {
    min-height:38px;
    text-align:center;
    font-size:20px;
    font-weight:800;
    margin:20px 0 8px;
}
.explanation {
    text-align:center;
    color:#71658f;
    font-size:16px;
    min-height:25px;
}
.next-wrap { text-align:center;margin:18px 0 0; }
.next-wrap .btn { min-width:230px; }
.result-card {
    max-width:600px;
    margin:35px auto 0;
    padding:45px 25px;
    text-align:center;
}
.result-card h2 {
    color:#5b49a0;
    font-size:clamp(30px,5vw,45px);
}
.score {
    font-size:65px;
    color:#8b6feb;
    font-weight:900;
    margin:10px;
}
.result-stars { color:#ffcd5f;font-size:36px;margin:15px; }
.result-message { font-size:20px;margin:20px; }
.result-buttons { display:flex;justify-content:center;gap:15px;flex-wrap:wrap; }
.exit { background:#5591f5;box-shadow:0 6px 0 #3972d0; }
@media(max-width:650px) {
    #game { padding:13px;min-height:700px; }
    .home-card { margin:15px auto;padding:35px 15px;min-height:510px; }
    .question-area { align-items:center; }
    .question-card { min-height:115px;padding:15px; }
    .timer { flex-basis:78px;height:78px; }
    .timer svg { width:78px;height:78px; }
    .timer circle { stroke-width:9; }
    #seconds { font-size:28px; }
    .options { grid-template-columns:1fr;gap:13px; }
    .option { min-height:60px;font-size:17px; }
    .topline { font-size:14px; }
}
</style>
</head>
<body>
<div id="game">
<div class="decor d1"></div><div class="decor d2"></div><div class="decor d3"></div>

<section id="home" class="screen active">
    <div class="card home-card">
        <h1>✦ QUIZ MASTER ✦</h1>
        <div class="subtitle">Let's make learning fun!</div>
        <div class="stars">★　✦　★</div>
        <button class="btn play" onclick="startGame()">PLAY ▶</button>
        <div class="small">10 QUESTIONS　•　10 SECONDS</div>
    </div>
</section>

<section id="quiz" class="screen">
    <div class="topline">
        <span>✦ QUIZ MASTER</span>
        <span id="questionNumber">QUESTION 1 / 10</span>
        <button class="sound" id="soundButton" onclick="toggleSound()">🔊 Sound ON</button>
    </div>
    <div class="progress"><div id="progressFill"></div></div>

    <div class="question-area">
        <div class="card question-card" id="questionText"></div>
        <div class="timer">
            <svg viewBox="0 0 100 100">
                <circle id="timerRing" cx="50" cy="50" r="44"></circle>
            </svg>
            <span id="seconds">10</span>
        </div>
    </div>

    <div class="options" id="options"></div>
    <div class="feedback" id="feedback"></div>
    <div class="explanation" id="explanation"></div>
    <div class="next-wrap" id="nextWrap"></div>
</section>

<section id="result" class="screen">
    <div class="card result-card">
        <h2>QUIZ COMPLETED!</h2>
        <div class="result-stars">★　★　★</div>
        <div style="color:#877da0;font-weight:800;">YOUR SCORE</div>
        <div class="score" id="finalScore">0 / 10</div>
        <div class="result-message" id="resultMessage"></div>
        <div class="result-buttons">
            <button class="btn" onclick="startGame()">PLAY AGAIN ↻</button>
            <button class="btn exit" onclick="showScreen('home')">HOME</button>
        </div>
    </div>
</section>
</div>

<script>
const originalQuestions = [
{question:"Which planet is known as the Red Planet?",options:["Earth","Mars","Jupiter","Venus"],answer:"Mars",explanation:"Mars is called the Red Planet because of its reddish surface."},
{question:"What is the capital of France?",options:["London","Rome","Paris","Berlin"],answer:"Paris",explanation:"Paris is the capital city of France."},
{question:"How many sides does a triangle have?",options:["Three","Four","Five","Six"],answer:"Three",explanation:"A triangle is a shape with three sides."},
{question:"Which animal is known as the King of the Jungle?",options:["Tiger","Elephant","Lion","Bear"],answer:"Lion",explanation:"The lion is popularly known as the King of the Jungle."},
{question:"What is the largest ocean in the world?",options:["Atlantic","Indian","Arctic","Pacific"],answer:"Pacific",explanation:"The Pacific Ocean is the largest ocean on Earth."},
{question:"Which gas do plants absorb?",options:["Oxygen","Carbon dioxide","Nitrogen","Hydrogen"],answer:"Carbon dioxide",explanation:"Plants absorb carbon dioxide during photosynthesis."},
{question:"How many days are there in a leap year?",options:["364","365","366","367"],answer:"366",explanation:"A leap year has 366 days."},
{question:"Which is the fastest land animal?",options:["Horse","Cheetah","Leopard","Deer"],answer:"Cheetah",explanation:"The cheetah is the fastest land animal."},
{question:"What is H2O commonly known as?",options:["Salt","Water","Oxygen","Sugar"],answer:"Water",explanation:"H2O is the chemical formula for water."},
{question:"Which star is closest to Earth?",options:["Sirius","Sun","Polaris","Vega"],answer:"Sun",explanation:"The Sun is the closest star to Earth."}
];

let questions=[], index=0, score=0, selected=null;
let started=0, timer=null, soundOn=true, audio=null, musicTimer=null;
let lastTick=-1, voiceOn=true;

function showScreen(id) {
    stopTimer();
    document.querySelectorAll(".screen").forEach(s=>s.classList.remove("active"));
    document.getElementById(id).classList.add("active");
    if(id==="home") stopMusic();
}

function initAudio() {
    if(!audio) {
        const AC=window.AudioContext||window.webkitAudioContext;
        if(AC) audio=new AC();
    }
    if(audio && audio.state==="suspended") audio.resume();
}

function tone(freq,duration=0.09,volume=0.08) {
    if(!soundOn) return;
    initAudio();
    if(!audio) return;
    const osc=audio.createOscillator();
    const gain=audio.createGain();
    osc.type="sine";
    osc.frequency.value=freq;
    gain.gain.setValueAtTime(volume,audio.currentTime);
    gain.gain.exponentialRampToValueAtTime(0.001,audio.currentTime+duration);
    osc.connect(gain);gain.connect(audio.destination);
    osc.start();osc.stop(audio.currentTime+duration);
}

function startMusic() {
    stopMusic();
    if(!soundOn) return;
    const notes=[392,494,587,494,440,523,659,523];
    let n=0;
    musicTimer=setInterval(()=>{
        if(soundOn && audio) tone(notes[n++%notes.length],0.28,0.018);
    },350);
}

function stopMusic() {
    if(musicTimer) clearInterval(musicTimer);
    musicTimer=null;
}

function toggleSound() {
    soundOn=!soundOn;
    document.getElementById("soundButton").textContent=soundOn?"🔊 Sound ON":"🔇 Sound OFF";
    if(soundOn) {
        initAudio();
        startMusic();
        tone(660,0.15);
    } else {
        stopMusic();
    }
}

function speakQuestion() {
    if(!voiceOn || !soundOn || !window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    const q=questions[index];
    const msg=new SpeechSynthesisUtterance(
        "Question " +(index+1)+". "+q.question+". Options. "+q.options.join(". ")
    );
    msg.lang="en-US";
    msg.rate=0.88;
    const voices=window.speechSynthesis.getVoices();
    const female=voices.find(v=>/female|zira|samantha|aria|jenny|susan/i.test(v.name));
    if(female) msg.voice=female;
    window.speechSynthesis.speak(msg);
}

function stopTimer() {
    if(timer) clearInterval(timer);
    timer=null;
}

function startGame() {
    initAudio();
    stopTimer();
    stopMusic();
    if(window.speechSynthesis) window.speechSynthesis.cancel();

    questions=originalQuestions.map(q=>({...q,options:[...q.options]}));
    for(let i=questions.length-1;i>0;i--) {
        const j=Math.floor(Math.random()*(i+1));
        [questions[i],questions[j]]=[questions[j],questions[i]];
    }
    index=0;score=0;selected=null;lastTick=-1;
    showScreen("quiz");
    if(soundOn) startMusic();
    renderQuestion();
}

function renderQuestion() {
    stopTimer();
    selected=null;
    const q=questions[index];
    document.getElementById("questionNumber").textContent=
        "QUESTION "+(index+1)+" / "+questions.length;
    document.getElementById("progressFill").style.width=
        ((index+1)/questions.length*100)+"%";
    document.getElementById("questionText").textContent=q.question;
    document.getElementById("feedback").textContent="";
    document.getElementById("explanation").textContent="";
    document.getElementById("nextWrap").innerHTML="";
    document.getElementById("seconds").textContent="10";
    document.getElementById("timerRing").style.stroke="#5591f5";
    document.getElementById("timerRing").style.strokeDashoffset="0";

    const container=document.getElementById("options");
    container.innerHTML="";
    q.options.forEach((option,i)=>{
        const b=document.createElement("button");
        b.className="option";
        b.textContent=String.fromCharCode(65+i)+".  "+option;
        b.onclick=()=>chooseAnswer(option);
        container.appendChild(b);
    });

    started=Date.now();
    lastTick=-1;
    timer=setInterval(updateTimer,100);
    speakQuestion();
}

function updateTimer() {
    if(selected!==null) return;
    const elapsed=(Date.now()-started)/1000;
    const left=Math.max(0,10-elapsed);
    const shown=Math.ceil(left);
    document.getElementById("seconds").textContent=shown;
    document.getElementById("timerRing").style.strokeDashoffset=
        (276.46*(1-left/10)).toString();
    document.getElementById("timerRing").style.stroke=left<=3?"#ef5b73":"#5591f5";

    if(shown!==lastTick) {
        lastTick=shown;
        if(shown>0) tone(750,0.07,0.045);
    }
    if(left<=0) chooseAnswer(null);
}

function chooseAnswer(option) {
    if(selected!==null) return;
    selected=option;
    stopTimer();
    if(window.speechSynthesis) window.speechSynthesis.cancel();

    const q=questions[index];
    const buttons=document.querySelectorAll(".option");
    buttons.forEach((b,i)=>{
        const answer=q.options[i];
        b.disabled=true;
        if(answer===q.answer) b.classList.add("correct");
        if(option!==null && answer===option && answer!==q.answer)
            b.classList.add("wrong");
    });

    const feedback=document.getElementById("feedback");
    if(option===q.answer) {
        score++;
        feedback.textContent="★ Wonderful! Correct Answer!";
        feedback.style.color="#39a87c";
        tone(950,0.25,0.12);
        setTimeout(()=>tone(1250,0.22,0.09),130);
    } else if(option===null) {
        feedback.textContent="⏰ Time's up!";
        feedback.style.color="#ef5b73";
        tone(280,0.28,0.12);
    } else {
        feedback.textContent="Not quite! Keep learning!";
        feedback.style.color="#ef5b73";
        tone(280,0.25,0.12);
    }

    document.getElementById("explanation").textContent=q.explanation;
    document.getElementById("nextWrap").innerHTML=
        '<button class="btn" onclick="nextQuestion()">NEXT →</button>';
}

function nextQuestion() {
    index++;
    if(index>=questions.length) {
        finishGame();
    } else {
        renderQuestion();
    }
}

function finishGame() {
    stopTimer();
    stopMusic();
    if(window.speechSynthesis) window.speechSynthesis.cancel();
    showScreen("result");
    document.getElementById("finalScore").textContent=score+" / "+questions.length;
    const message=score>=8?"Amazing performance! 🏆":
                  score>=5?"Great effort! Keep going!":
                  "Good try! Practice makes progress!";
    document.getElementById("resultMessage").textContent=message;
}
</script>
</body>
</html>
"""

components.html(GAME, height=735, scrolling=True)
