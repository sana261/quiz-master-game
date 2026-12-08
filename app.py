
import streamlit as st
import streamlit.components.v1 as components
import time
import random

st.set_page_config(
    page_title="Quiz Master 4.0",
    page_icon="🎮",
    layout="centered"
)

QUESTIONS = [
    {
        "question": "What is the capital of Pakistan?",
        "options": ["Lahore", "Islamabad", "Karachi", "Quetta"],
        "answer": "Islamabad",
        "explanation": "Islamabad is the capital city of Pakistan."
    },
    {
        "question": "Which planet is known as the Red Planet?",
        "options": ["Earth", "Venus", "Mars", "Jupiter"],
        "answer": "Mars",
        "explanation": "Mars is called the Red Planet because of its reddish appearance."
    },
    {
        "question": "How many sides does a triangle have?",
        "options": ["Two", "Three", "Four", "Five"],
        "answer": "Three",
        "explanation": "A triangle has three sides."
    },
    {
        "question": "Which is the largest ocean in the world?",
        "options": ["Atlantic", "Indian", "Arctic", "Pacific"],
        "answer": "Pacific",
        "explanation": "The Pacific Ocean is the largest ocean on Earth."
    },
    {
        "question": "Who wrote Romeo and Juliet?",
        "options": ["Charles Dickens", "William Shakespeare", "Mark Twain", "Jane Austen"],
        "answer": "William Shakespeare",
        "explanation": "William Shakespeare wrote the famous play Romeo and Juliet."
    },
    {
        "question": "What is 12 multiplied by 8?",
        "options": ["84", "96", "108", "88"],
        "answer": "96",
        "explanation": "12 multiplied by 8 equals 96."
    },
    {
        "question": "Which gas do plants absorb?",
        "options": ["Oxygen", "Nitrogen", "Carbon dioxide", "Hydrogen"],
        "answer": "Carbon dioxide",
        "explanation": "Plants absorb carbon dioxide during photosynthesis."
    },
    {
        "question": "Which animal is known as the King of the Jungle?",
        "options": ["Tiger", "Elephant", "Lion", "Leopard"],
        "answer": "Lion",
        "explanation": "The lion is popularly known as the King of the Jungle."
    },
    {
        "question": "How many days are there in a leap year?",
        "options": ["364", "365", "366", "367"],
        "answer": "366",
        "explanation": "A leap year has 366 days."
    },
    {
        "question": "Which language is used for web page structure?",
        "options": ["Python", "HTML", "C++", "Java"],
        "answer": "HTML",
        "explanation": "HTML provides the structure of web pages."
    }
]

if "questions" not in st.session_state:
    st.session_state.questions = QUESTIONS.copy()
    random.shuffle(st.session_state.questions)

if "index" not in st.session_state:
    st.session_state.index = 0

if "score" not in st.session_state:
    st.session_state.score = 0

if "selected" not in st.session_state:
    st.session_state.selected = None

if "started" not in st.session_state:
    st.session_state.started = time.time()

if "finished" not in st.session_state:
    st.session_state.finished = False

if "sound_enabled" not in st.session_state:
    st.session_state.sound_enabled = False

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #17133b, #35215e, #172b4d);
    color: white;
}
h1, h2, h3, p, label {
    color: white !important;
}
.main-title {
    text-align: center;
    font-size: 43px;
    font-weight: 900;
    color: #ffe66d;
    text-shadow: 0 0 18px #ffb703;
}
.subtitle {
    text-align: center;
    color: #ded6ff;
    font-size: 17px;
}
.question-card {
    background: #28204b;
    border: 2px solid #a78bfa;
    border-radius: 20px;
    padding: 25px;
    margin: 15px 0;
    text-align: center;
    font-size: 23px;
    font-weight: bold;
}
.timer {
    text-align: center;
    font-size: 30px;
    font-weight: bold;
    color: #ffe66d;
}
.result-card {
    background: #28204b;
    border: 2px solid #a78bfa;
    padding: 25px;
    border-radius: 20px;
    text-align: center;
}
div.stButton > button {
    width: 100%;
    min-height: 55px;
    border-radius: 14px;
    font-weight: bold;
    font-size: 17px;
    border: 2px solid #ffffff55;
    background: #483477;
    color: white;
    transition: 0.2s;
}
div.stButton > button:hover {
    background: #7553b8;
    border-color: #ffe66d;
    color: white;
}
div[data-testid="stProgressBar"] > div > div {
    background-color: #ffe66d;
}
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">🎮 QUIZ MASTER</div>', unsafe_allow_html=True)
st.markdown('<div class="subtitle">VERSION 4.0 • Challenge Your Brain!</div>', unsafe_allow_html=True)

# Browser voice and sound controls
components.html("""
<div style="text-align:center; margin:12px 0;">
<button id="enable" style="
background:#ffe66d;color:#241747;border:0;border-radius:12px;
padding:12px 24px;font-size:16px;font-weight:bold;cursor:pointer;">
🔊 Enable Voice & Sound
</button>
</div>
<script>
const btn = document.getElementById("enable");
btn.onclick = function() {
    try {
        const msg = new SpeechSynthesisUtterance("Welcome to Quiz Master. Let's begin!");
        msg.lang = "en-US";
        msg.rate = 0.9;
        const voices = speechSynthesis.getVoices();
        const female = voices.find(v =>
            /female|zira|samantha|aria|jenny/i.test(v.name)
        );
        if (female) msg.voice = female;
        speechSynthesis.cancel();
        speechSynthesis.speak(msg);

        const AudioContext = window.AudioContext || window.webkitAudioContext;
        const ctx = new AudioContext();
        ctx.resume();
        btn.innerText = "✅ Sound Enabled";
    } catch(e) {
        btn.innerText = "⚠️ Voice unavailable in this browser";
    }
};
</script>
""", height=75)

if not st.session_state.finished:

    index = st.session_state.index
    question = st.session_state.questions[index]

    st.progress(index / len(st.session_state.questions))
    st.markdown(
        f"<p style='text-align:center;'>QUESTION {index + 1} / {len(st.session_state.questions)}</p>",
        unsafe_allow_html=True
    )

    st.markdown(
        f"<div class='question-card'>{question['question']}</div>",
        unsafe_allow_html=True
    )

    # Countdown display
    elapsed = time.time() - st.session_state.started
    remaining = max(0, 10 - int(elapsed))

    st.markdown(
        f"<div class='timer'>⏱️ {remaining} seconds</div>",
        unsafe_allow_html=True
    )

    components.html("""
    <script>
    const parentDoc = window.parent.document;
    if (!window.parent.quizTickInterval) {
        window.parent.quizTickInterval = setInterval(() => {
            try {
                const AudioContext = window.parent.AudioContext ||
                                     window.parent.webkitAudioContext;
                if (!AudioContext) return;
                if (!window.parent.quizAudioCtx)
                    window.parent.quizAudioCtx = new AudioContext();
                const ctx = window.parent.quizAudioCtx;
                if (ctx.state !== "running") return;
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.frequency.value = 750;
                gain.gain.value = 0.035;
                osc.start();
                osc.stop(ctx.currentTime + 0.055);
            } catch(e) {}
        }, 1000);
    }
    </script>
    """, height=0)

    if elapsed >= 10 and st.session_state.selected is None:
        st.session_state.selected = "__TIMEOUT__"
        st.rerun()

    if st.session_state.selected is None:

        colors = ["#563d91", "#245d79", "#8a426f", "#766027"]

        for i, option in enumerate(question["options"]):
            st.markdown(
                f"<div style='height:3px;background:{colors[i]};'></div>",
                unsafe_allow_html=True
            )
            if st.button(f"{'🟣' if i == 0 else '🔵' if i == 1 else '🩷' if i == 2 else '🟡'}  {option}", key=f"option_{index}_{i}"):
                st.session_state.selected = option
                if option == question["answer"]:
                    st.session_state.score += 1
                st.rerun()

        # Refresh timer once per second
        time.sleep(0.1)
        st.rerun()

    else:
        selected = st.session_state.selected
        correct = question["answer"]

        if selected == "__TIMEOUT__":
            st.error("⏰ Time is up!")
        elif selected == correct:
            st.success("🎉 Excellent! Correct Answer!")
        else:
            st.error("❌ Incorrect Answer!")

        st.markdown(f"**Your answer:** {selected if selected != '__TIMEOUT__' else 'No answer'}")
        st.markdown(f"**Correct answer:** {correct}")
        st.info("💡 " + question["explanation"])

        components.html("""
        <script>
        try {
            const AudioContext = window.parent.AudioContext ||
                                 window.parent.webkitAudioContext;
            const ctx = new AudioContext();
            ctx.resume().then(() => {
                const osc = ctx.createOscillator();
                const gain = ctx.createGain();
                osc.connect(gain);
                gain.connect(ctx.destination);
                osc.frequency.value = 660;
                gain.gain.value = 0.08;
                osc.start();
                osc.stop(ctx.currentTime + 0.18);
            });
        } catch(e) {}
        </script>
        """, height=0)

        if st.button("➡️ NEXT QUESTION"):
            if index + 1 < len(st.session_state.questions):
                st.session_state.index += 1
                st.session_state.selected = None
                st.session_state.started = time.time()
            else:
                st.session_state.finished = True
            st.rerun()

else:
    st.markdown("<div class='result-card'>", unsafe_allow_html=True)
    st.markdown("## 🏆 QUIZ COMPLETED!")
    st.markdown(f"# {st.session_state.score} / {len(st.session_state.questions)}")
    percentage = st.session_state.score / len(st.session_state.questions) * 100
    st.markdown(f"### Your Score: {percentage:.0f}%")

    if percentage == 100:
        st.balloons()
        st.success("Perfect Score! Amazing work!")
    elif percentage >= 70:
        st.success("Great job! Keep learning!")
    elif percentage >= 40:
        st.info("Good effort! You can improve!")
    else:
        st.warning("Keep practicing. You can do it!")

    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("🔄 PLAY AGAIN"):
        for key in ["questions", "index", "score", "selected", "started", "finished"]:
            if key in st.session_state:
                del st.session_state[key]
        st.rerun()
