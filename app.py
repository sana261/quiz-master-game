
import streamlit as st
import random
import time
from streamlit_autorefresh import st_autorefresh

st.set_page_config(
    page_title="Quiz Master",
    page_icon="🎮",
    layout="centered"
)

# ---------- DESIGN ----------
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #e4dcff, #ffe0ef);
}
.main .block-container {
    max-width: 850px;
    padding-top: 2rem;
}
h1, h2, h3, p {
    color: #55447f;
}
.hero {
    background: rgba(255,255,255,0.88);
    padding: 35px 20px;
    border-radius: 28px;
    text-align: center;
    box-shadow: 0 8px 25px #b9a8d866;
}
.question-card {
    background: white;
    padding: 30px 20px;
    border-radius: 22px;
    text-align: center;
    box-shadow: 0 5px 20px #b9a8d855;
    margin: 15px 0;
}
.timer {
    background: white;
    color: #715bd1;
    border: 6px solid #a994f5;
    width: 85px;
    height: 85px;
    border-radius: 50%;
    display: flex;
    justify-content: center;
    align-items: center;
    font-size: 30px;
    font-weight: bold;
    margin: 10px auto;
}
.stButton > button {
    background: #eee9ff;
    color: #55447f;
    border: 2px solid #d7cafa;
    border-radius: 15px;
    min-height: 58px;
    font-size: 18px;
    font-weight: 600;
    width: 100%;
}
.stButton > button:hover {
    background: #ded4ff;
    color: #55447f;
    border-color: #a994f5;
}
.answer-good {
    background: #5595f5;
    color: white;
    padding: 15px;
    border-radius: 14px;
    margin: 8px 0;
    text-align: center;
    font-weight: bold;
}
.answer-bad {
    background: #ef647d;
    color: white;
    padding: 15px;
    border-radius: 14px;
    margin: 8px 0;
    text-align: center;
    font-weight: bold;
}
.answer-normal {
    background: #eee9ff;
    color: #55447f;
    padding: 15px;
    border-radius: 14px;
    margin: 8px 0;
    text-align: center;
}
</style>
""", unsafe_allow_html=True)

# ---------- QUESTIONS ----------
QUESTIONS = [
    {
        "q": "Which planet is known as the Red Planet?",
        "options": ["Earth", "Mars", "Jupiter", "Venus"],
        "answer": "Mars",
        "explanation": "Mars is called the Red Planet because of its reddish surface."
    },
    {
        "q": "What is the capital of France?",
        "options": ["London", "Rome", "Paris", "Berlin"],
        "answer": "Paris",
        "explanation": "Paris is the capital city of France."
    },
    {
        "q": "How many sides does a triangle have?",
        "options": ["Three", "Four", "Five", "Six"],
        "answer": "Three",
        "explanation": "A triangle has three sides."
    },
    {
        "q": "Which animal is known as the King of the Jungle?",
        "options": ["Tiger", "Elephant", "Lion", "Bear"],
        "answer": "Lion",
        "explanation": "The lion is popularly known as the King of the Jungle."
    },
    {
        "q": "What is the largest ocean in the world?",
        "options": ["Atlantic", "Indian", "Arctic", "Pacific"],
        "answer": "Pacific",
        "explanation": "The Pacific Ocean is the largest ocean on Earth."
    },
    {
        "q": "Which gas do plants absorb?",
        "options": ["Oxygen", "Carbon dioxide", "Nitrogen", "Hydrogen"],
        "answer": "Carbon dioxide",
        "explanation": "Plants absorb carbon dioxide during photosynthesis."
    },
    {
        "q": "How many days are there in a leap year?",
        "options": ["364", "365", "366", "367"],
        "answer": "366",
        "explanation": "A leap year has 366 days."
    },
    {
        "q": "Which is the fastest land animal?",
        "options": ["Horse", "Cheetah", "Leopard", "Deer"],
        "answer": "Cheetah",
        "explanation": "The cheetah is the fastest land animal."
    },
    {
        "q": "What is H2O commonly known as?",
        "options": ["Salt", "Water", "Oxygen", "Sugar"],
        "answer": "Water",
        "explanation": "H2O is the chemical formula for water."
    },
    {
        "q": "Which star is closest to Earth?",
        "options": ["Sirius", "Sun", "Polaris", "Vega"],
        "answer": "Sun",
        "explanation": "The Sun is the closest star to Earth."
    }
]

# ---------- GAME STATE ----------
if "page" not in st.session_state:
    st.session_state.page = "home"

if "score" not in st.session_state:
    st.session_state.score = 0

if "index" not in st.session_state:
    st.session_state.index = 0

if "selected" not in st.session_state:
    st.session_state.selected = None

if "started" not in st.session_state:
    st.session_state.started = 0

if "game_questions" not in st.session_state:
    st.session_state.game_questions = []

def start_game():
    st.session_state.game_questions = random.sample(QUESTIONS, len(QUESTIONS))
    st.session_state.score = 0
    st.session_state.index = 0
    st.session_state.selected = None
    st.session_state.started = time.time()
    st.session_state.page = "quiz"

def next_question():
    st.session_state.index += 1
    st.session_state.selected = None
    st.session_state.started = time.time()

    if st.session_state.index >= len(st.session_state.game_questions):
        st.session_state.page = "result"

# ---------- HOME SCREEN ----------
if st.session_state.page == "home":
    st.markdown("""
    <div class="hero">
        <h1 style="font-size:48px;">✦ QUIZ MASTER ✦</h1>
        <h3>Let's make learning fun!</h3>
        <p>Test your knowledge and enjoy the challenge!</p>
        <h2>🌸 ⭐ 🎀 ⭐ 🌸</h2>
    </div>
    """, unsafe_allow_html=True)

    st.write("")
    st.write("")

    if st.button("▶  PLAY GAME", use_container_width=True):
        start_game()
        st.rerun()

    st.markdown(
        "<p style='text-align:center;'>10 Questions • 10 Seconds Each</p>",
        unsafe_allow_html=True
    )

# ---------- QUIZ SCREEN ----------
elif st.session_state.page == "quiz":

    q = st.session_state.game_questions[st.session_state.index]

    if st.session_state.selected is None:
        st_autorefresh(interval=1000, key="quiz_timer")

        elapsed = time.time() - st.session_state.started
        remaining = max(0, 10 - int(elapsed))

        if elapsed >= 10:
            st.session_state.selected = "__TIMEOUT__"
            st.rerun()
    else:
        remaining = max(
            0, 10 - int(time.time() - st.session_state.started)
        )

    st.markdown(
        f"<h2 style='text-align:center;'>QUIZ MASTER</h2>",
        unsafe_allow_html=True
    )

    st.progress(
        (st.session_state.index + 1) /
        len(st.session_state.game_questions)
    )

    st.markdown(
        f"<p style='text-align:center;'>QUESTION "
        f"{st.session_state.index + 1} / 10</p>",
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="timer">{remaining}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="question-card"><h2>{q["q"]}</h2></div>',
        unsafe_allow_html=True
    )

    if st.session_state.selected is None:
        left, right = st.columns(2)

        for i, option in enumerate(q["options"]):
            column = left if i % 2 == 0 else right

            with column:
                if st.button(
                    option,
                    key=f"option_{st.session_state.index}_{i}",
                    use_container_width=True
                ):
                    st.session_state.selected = option

                    if option == q["answer"]:
                        st.session_state.score += 1

                    st.rerun()

    else:
        st.markdown("### Your answers")

        for option in q["options"]:
            if option == q["answer"]:
                st.markdown(
                    f'<div class="answer-good">✓ {option}</div>',
                    unsafe_allow_html=True
                )
            elif option == st.session_state.selected:
                st.markdown(
                    f'<div class="answer-bad">✗ {option}</div>',
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    f'<div class="answer-normal">{option}</div>',
                    unsafe_allow_html=True
                )

        if st.session_state.selected == q["answer"]:
            st.success("Wonderful! Correct answer!")
        elif st.session_state.selected == "__TIMEOUT__":
            st.error("Time's up!")
        else:
            st.error("Not quite! Keep learning!")

        st.info(q["explanation"])

        if st.button("NEXT  →", use_container_width=True):
            next_question()
            st.rerun()

# ---------- RESULT SCREEN ----------
elif st.session_state.page == "result":

    st.markdown("""
    <div class="hero">
        <h1>🎉 QUIZ COMPLETED! 🎉</h1>
        <h2>⭐ 🌸 ⭐</h2>
        <h3>Your final score</h3>
    </div>
    """, unsafe_allow_html=True)

    st.markdown(
        f"<h1 style='text-align:center;font-size:65px;'>"
        f"{st.session_state.score} / 10</h1>",
        unsafe_allow_html=True
    )

    if st.session_state.score >= 8:
        st.success("Amazing performance!")
    elif st.session_state.score >= 5:
        st.info("Great effort! Keep going!")
    else:
        st.info("Good try! Practice makes progress!")

    if st.button("🔄 PLAY AGAIN", use_container_width=True):
        start_game()
        st.rerun()

    if st.button("🏠 HOME", use_container_width=True):
        st.session_state.page = "home"
        st.rerun()
