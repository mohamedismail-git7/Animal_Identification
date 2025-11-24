"""
app.py - Animal Identification System (Streamlit + Prolog)

Features:
- Streamlit UI with custom CSS and responsive layout
- Prolog integration via pyswip (loads animal_kb.pl)
- Quiz-style yes/no questions, includes "can_bark" and "can_meow"
- Session state handling for multi-page flow: welcome, quiz, results
- Defensive checks when Prolog/KB missing
- Helpful comments and utility functions
- Friendly UI with restart/play-again/home actions

Run:
    streamlit run app.py

Requirements:
- streamlit
- pyswip
- swipl (installed system-wide)
- animal_kb.pl present in same directory

Author: ChatGPT (adapted for your needs)
"""

import streamlit as st
import time
import os
import sys
from pyswip import Prolog

# ---------------------------
# Page configuration & meta
# ---------------------------
st.set_page_config(
    page_title="Animal Identification System",
    page_icon="🾾",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# ---------------------------
# Custom CSS (keeps your original design + tweaks)
# ---------------------------
st.markdown("""
<style>
    /* Import custom font */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&display=swap');

    .stApp {
        background-color: #fcfcf9;
        font-family: 'Inter', sans-serif;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    .stDeployButton {display: none;}
    .stAlert {display: none !important;}
    .element-container:has(.stAlert) {display: none !important;}

    .custom-card {
        background: #fffffd;
        border-radius: 12px;
        border: 1px solid rgba(94, 82, 64, 0.12);
        padding: 24px;
        box-shadow: 0 1px 3px rgba(0, 0, 0, 0.04);
        margin-bottom: 20px;
    }

    .main-header {
        text-align: center;
        padding: 20px 20px 10px 20px;
        margin-bottom: 20px;
    }
    .main-header h1 {
        color: #13343b;
        font-size: clamp(24px, 5vw, 36px);
        font-weight: 600;
        margin-bottom: 0;
    }

    .animal-scroll-container {
        max-height: 350px;
        overflow-y: auto;
        overflow-x: hidden;
        padding: 10px;
        border-radius: 8px;
        background: rgba(59, 130, 246, 0.02);
    }

    .animal-item {
        background: rgba(59, 130, 246, 0.08);
        border: 1px solid rgba(94, 82, 64, 0.2);
        border-radius: 8px;
        padding: 16px 12px;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 8px;
        transition: all 0.2s;
        min-height: 90px;
        cursor: default;
        margin-bottom: 10px;
    }
    .animal-item:hover { transform: translateY(-2px); background: rgba(245, 158, 11, 0.08); box-shadow: 0 4px 8px rgba(0, 0, 0, 0.08); }

    .animal-emoji { font-size: clamp(28px, 4vw, 36px); line-height: 1; }
    .animal-name { font-size: clamp(12px, 2vw, 14px); font-weight: 500; text-align: center; color: #13343b; }

    .progress-container { background: rgba(94, 82, 64, 0.12); border-radius: 9999px; height: 8px; overflow: hidden; margin: 16px 0; }
    .progress-fill { height: 100%; background: linear-gradient(90deg, #21808d, #1d7480); transition: width 0.3s ease; }

    .question-card { background: #fffffd; border-radius: 12px; border: 1px solid rgba(94, 82, 64, 0.12); padding: clamp(20px, 5vw, 40px); text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.04); margin: 20px 0; }
    .question-text { font-size: clamp(18px, 4vw, 28px); font-weight: 600; color: #13343b; margin-bottom: 24px; line-height: 1.4; }

    .sidebar-card { background: #fffffd; border-radius: 12px; border: 1px solid rgba(94, 82, 64, 0.12); padding: 16px; position: sticky; top: 20px; max-height: calc(100vh - 40px); overflow-y: auto; }

    .remaining-count { text-align: center; font-size: clamp(16px, 3vw, 18px); font-weight: 600; padding: 12px; background: rgba(239, 68, 68, 0.08); border-radius: 8px; margin: 16px 0; }
    .remaining-animal { display:flex; align-items:center; gap:8px; padding:10px; background: rgba(147, 51, 234, 0.08); border:1px solid rgba(94,82,64,0.2); border-radius:6px; margin-bottom:8px; transition:all 0.2s; font-size: clamp(12px,2vw,14px); }
    .remaining-animal.eliminated { opacity: 0.4; text-decoration: line-through; background: rgba(239, 68, 68, 0.08); }

    .result-emoji { font-size: clamp(60px, 10vw, 80px); text-align: center; margin: 20px 0; }
    .result-name { font-size: clamp(24px, 5vw, 32px); font-weight: 600; color: #21808d; text-align:center; margin-bottom:16px; text-transform: capitalize; }
    .result-description { font-size: clamp(14px, 3vw, 18px); color: #626c71; text-align:center; line-height:1.6; margin-bottom:24px; }

    .characteristic-item { padding: 10px 12px; margin-bottom:8px; background: rgba(249,115,22,0.08); border-radius:6px; border-left:3px solid #21808d; font-size: clamp(12px,2vw,14px); }

    .summary-item { display:flex; justify-content:space-between; align-items:center; padding: 12px; margin-bottom: 8px; background: rgba(236,72,153,0.08); border-radius:6px; border-left:3px solid rgba(94,82,64,0.2); flex-wrap:wrap; gap:8px; font-size: clamp(12px,2vw,14px); }
    .summary-answer-yes { background: rgba(34,197,94,0.08); color: #21808d; padding:4px 12px; border-radius:6px; font-weight:600; font-size: clamp(12px,2vw,14px); }
    .summary-answer-no { background: rgba(239,68,68,0.08); color: #c0152f; padding:4px 12px; border-radius:6px; font-weight:600; font-size: clamp(12px,2vw,14px); }

    .stButton > button { background: #21808d; color: #fcfcf9; border:none; padding: clamp(10px,2vw,12px) clamp(16px,3vw,24px); border-radius:10px; font-weight:500; font-size: clamp(14px,2vw,16px); transition:all 0.2s; width:100%; }
    .stButton > button:hover { background: #1d7480; transform: translateY(-2px); box-shadow: 0 10px 15px -3px rgba(0,0,0,0.1); }

    .responsive-container { max-width:100%; padding:0 clamp(10px,2vw,20px); }

    @media (max-width: 768px) {
        .main-header { padding: 15px 10px 10px 10px; }
        .custom-card { padding: 16px; }
        .question-card { padding: 20px 16px; }
        .sidebar-card { margin-top: 20px; }
        .animal-scroll-container { max-height: 300px; }
    }

    @media (prefers-color-scheme: dark) {
        .stApp { background-color: #1f2121; }
        .custom-card, .question-card, .sidebar-card { background: #262828; border-color: rgba(119,124,124,0.3); }
        .main-header h1, .question-text, .result-name, .animal-name { color: #f5f5f5; }
        .result-description { color: rgba(167,169,169,0.7); }
        .animal-scroll-container { background: rgba(119,124,124,0.1); }
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------
# Knowledge base file helper
# ---------------------------
KB_FILENAMES_TRY = [
    "animal_kb.pl",
    os.path.join(os.getcwd(), "animal_kb.pl"),
    os.path.join(os.path.dirname(__file__), "animal_kb.pl") if '__file__' in globals() else "animal_kb.pl"
]

def find_kb_file():
    """Try to locate the Prolog KB file in likely locations."""
    for p in KB_FILENAMES_TRY:
        try:
            if p and os.path.exists(p):
                return p
        except Exception:
            continue
    return None

# ---------------------------
# Initialize Prolog safely
# ---------------------------
@st.cache_resource
def init_prolog_engine():
    """
    Initialize Prolog engine and consult the knowledge base.
    Returns Prolog() instance or None if something failed.
    """
    try:
        prolog = Prolog()
    except Exception as e:
        # pyswip may throw if swipl not installed
        st.warning("pyswip Prolog engine failed to initialize. Ensure SWI-Prolog is installed.")
        return None

    kb_path = find_kb_file()
    if not kb_path:
        return None

    try:
        prolog.consult(kb_path)
    except Exception as e:
        # consult might fail if file has syntax errors
        return None

    return prolog

# ---------------------------
# Animal metadata dictionary
# ---------------------------
ANIMAL_INFO = {
    "lion": {
        "emoji": "🦁",
        "description": "Lions are large carnivorous cats known as the 'King of the Jungle'. They live in prides and are native to Africa.",
        "characteristics": ["Large", "Has fur", "Carnivore", "Makes roaring sound", "Lives in groups"],
        "habitat": "African savannas and grasslands"
    },
    "tiger": {
        "emoji": "🐅",
        "description": "Tigers are the largest wild cats with distinctive orange coat and black stripes. They are solitary hunters.",
        "characteristics": ["Large", "Has fur", "Has stripes", "Carnivore", "Solitary hunter"],
        "habitat": "Forests and grasslands in Asia"
    },
    "dog": {
        "emoji": "🐕",
        "description": "Dogs are domesticated mammals and loyal companions to humans. They come in many breeds and sizes.",
        "characteristics": ["Domesticated", "Has fur", "Makes barking sound", "Four legs", "Social animal"],
        "habitat": "Worldwide, as pets and working animals"
    },
    "cat": {
        "emoji": "🐱",
        "description": "Cats are small domesticated carnivorous mammals, known for their independence and hunting skills.",
        "characteristics": ["Small", "Domesticated", "Has fur", "Makes meowing sound", "Good climbers"],
        "habitat": "Worldwide, primarily as pets"
    },
    "parrot": {
        "emoji": "🦜",
        "description": "Parrots are colorful birds known for their ability to mimic sounds and their intelligence.",
        "characteristics": ["Has feathers", "Can fly", "Colorful", "Can mimic sounds", "Has wings"],
        "habitat": "Tropical and subtropical regions"
    },
    "eagle": {
        "emoji": "🦅",
        "description": "Eagles are large birds of prey with excellent eyesight and powerful talons for hunting.",
        "characteristics": ["Large", "Has feathers", "Can fly", "Sharp talons", "Excellent eyesight"],
        "habitat": "Mountains, forests, and near water bodies"
    },
    "shark": {
        "emoji": "🦈",
        "description": "Sharks are large marine predators with cartilaginous skeletons and sharp teeth.",
        "characteristics": ["Large", "Lives in water", "Has scales", "Carnivore", "Ancient species"],
        "habitat": "Oceans worldwide"
    },
    "dolphin": {
        "emoji": "🐬",
        "description": "Dolphins are intelligent marine mammals known for their playful behavior and communication skills.",
        "characteristics": ["Large", "Lives in water", "Mammal", "Intelligent", "Social animal"],
        "habitat": "Oceans and seas worldwide"
    },
    "butterfly": {
        "emoji": "🦋",
        "description": "Butterflies are insects with colorful wings that undergo complete metamorphosis from caterpillars.",
        "characteristics": ["Small", "Can fly", "Has wings", "Colorful", "Undergoes metamorphosis"],
        "habitat": "Gardens, meadows, and forests"
    },
    "spider": {
        "emoji": "🕷️",
        "description": "Spiders are small arachnids with eight legs that create webs to catch prey.",
        "characteristics": ["Small", "Eight legs", "Makes webs", "Predator", "No wings"],
        "habitat": "Worldwide, in various environments"
    }
}

# ---------------------------
# Questions list (supports bark & meow)
# ---------------------------
QUESTIONS = [
    {"id": "has_fur", "question": "Does the animal have fur?", "predicate": "has_fur"},
    {"id": "has_stripes", "question": "Does the animal have stripes?", "predicate": "has_stripes"},
    {"id": "can_fly", "question": "Can the animal fly?", "predicate": "can_fly"},
    {"id": "lives_in_water", "question": "Does the animal live in water?", "predicate": "lives_in_water"},
    {"id": "is_large", "question": "Is the animal large in size?", "predicate": "is_large"},
    {"id": "is_domesticated", "question": "Is the animal domesticated (kept as pets)?", "predicate": "is_domesticated"},
    {"id": "is_carnivore", "question": "Is the animal a carnivore (eats meat)?", "predicate": "is_carnivore"},
    {"id": "has_feathers", "question": "Does the animal have feathers?", "predicate": "has_feathers"},
    {"id": "can_bark", "question": "Can the animal bark?", "predicate": "can_bark"},
    {"id": "can_meow", "question": "Can the animal meow?", "predicate": "can_meow"}
]

# ---------------------------
# Prolog wrapper helpers
# ---------------------------
def prolog_atom_to_str(atom):
    """
    Convert a Prolog atom (from pyswip) into a python string safely.
    pyswip returns strings already as Python strings for simple atoms.
    """
    try:
        return str(atom)
    except Exception:
        return atom

def get_all_animals(prolog):
    """Return list of animal atoms from Prolog KB."""
    if prolog is None:
        return []
    try:
        animals = list(prolog.query("animal(X)"))
        return [prolog_atom_to_str(a["X"]) for a in animals]
    except Exception:
        return []

def check_predicate(prolog, predicate, animal_atom):
    """
    Check predicate(animal) in Prolog.
    predicate: string like 'has_fur'
    animal_atom: python string like 'dog' or 'lion'
    Returns True if Prolog proves predicate(animal).
    """
    if prolog is None:
        return False
    try:
        # Build a safe Prolog query. Example: has_fur(dog).
        # animal_atom should be an atom without quotes if simple.
        query = f"{predicate}({animal_atom})"
        result = list(prolog.query(query))
        return len(result) > 0
    except Exception:
        # If the query fails (predicate undefined etc.), we return False
        return False

def filter_animals_by_answer(prolog, animals, predicate, answer):
    """
    Filter list 'animals' by predicate according to boolean 'answer'.
    If answer==True keep animals where predicate(animal) holds.
    If answer==False keep animals where predicate(animal) does NOT hold.
    """
    filtered = []
    for animal in animals:
        has_property = check_predicate(prolog, predicate, animal)
        if (answer and has_property) or (not answer and not has_property):
            filtered.append(animal)
    return filtered

def identify_animal_prolog(prolog, questions_asked):
    """
    Use all answers to filter animals and return the first match (or None).
    questions_asked: list of dicts with keys 'predicate' and 'answer'
    """
    if prolog is None:
        return None
    try:
        all_animals = get_all_animals(prolog)
        possible = all_animals.copy()
        for qa in questions_asked:
            possible = filter_animals_by_answer(prolog, possible, qa['predicate'], qa['answer'])
            if not possible:
                break
        return possible[0] if possible else None
    except Exception:
        return None

# ---------------------------
# Session state & init
# ---------------------------
if 'screen' not in st.session_state:
    st.session_state.screen = 'welcome'
if 'current_question_index' not in st.session_state:
    st.session_state.current_question_index = 0
if 'possible_animals' not in st.session_state:
    st.session_state.possible_animals = []
if 'questions_asked' not in st.session_state:
    st.session_state.questions_asked = []
if 'identified_animal' not in st.session_state:
    st.session_state.identified_animal = None
if 'prolog' not in st.session_state:
    st.session_state.prolog = init_prolog_engine()

# Utility to reset quiz
def reset_quiz():
    prolog = st.session_state.prolog
    st.session_state.current_question_index = 0
    st.session_state.possible_animals = get_all_animals(prolog)
    st.session_state.questions_asked = []
    st.session_state.identified_animal = None

# Start quiz
def start_quiz():
    reset_quiz()
    st.session_state.screen = 'quiz'

# When user answers a yes/no button
def answer_question(answer_bool):
    question = QUESTIONS[st.session_state.current_question_index]
    predicate = question['predicate']
    prolog = st.session_state.prolog

    st.session_state.questions_asked.append({
        'question': question['question'],
        'answer': answer_bool,
        'predicate': predicate
    })

    st.session_state.possible_animals = filter_animals_by_answer(
        prolog,
        st.session_state.possible_animals,
        predicate,
        answer_bool
    )

    st.session_state.current_question_index += 1

    # If only one left or questions exhausted, finish
    if len(st.session_state.possible_animals) == 1 or st.session_state.current_question_index >= len(QUESTIONS):
        finish_quiz()

# Finish quiz and set result
def finish_quiz():
    prolog = st.session_state.prolog
    identified = identify_animal_prolog(prolog, st.session_state.questions_asked)

    if identified and identified in ANIMAL_INFO:
        animal_data = ANIMAL_INFO[identified].copy()
        animal_data['name'] = identified
        st.session_state.identified_animal = animal_data
    elif identified:
        st.session_state.identified_animal = {
            "emoji": "🐾",
            "name": identified,
            "description": "I identified this animal from the knowledge base but don't have full metadata for it.",
            "characteristics": [],
            "habitat": "Unknown"
        }
    else:
        st.session_state.identified_animal = {
            "emoji": "🤔",
            "name": "Unknown Animal",
            "description": "I couldn't identify your animal based on the answers. Try thinking of one of the available animals or answer more questions!",
            "characteristics": ["Mysterious", "Unknown traits"],
            "habitat": "Unknown habitat"
        }
    st.session_state.screen = 'results'

# Go to home (welcome)
def go_home():
    reset_quiz()
    st.session_state.screen = 'welcome'

# If Prolog KB is not loaded, show friendly error and abort
if st.session_state.prolog is None:
    kb_file = find_kb_file()
    if kb_file is None:
        st.error("⚠️ Prolog knowledge base not found. Please create 'animal_kb.pl' in the same directory. See instructions in repository.")
    else:
        st.error(f"⚠️ Prolog failed to load '{kb_file}'. Please ensure your KB has correct syntax and SWI-Prolog + pyswip are installed.")
    st.stop()

# Initialize possible_animals on first use
if not st.session_state.possible_animals:
    st.session_state.possible_animals = get_all_animals(st.session_state.prolog)

# ---------------------------
# UI: Welcome screen
# ---------------------------
if st.session_state.screen == 'welcome':
    st.markdown("""
    <div class="main-header">
        <h1>Animal Identification System</h1>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([0.5, 2, 0.5])
    with col2:
        st.markdown("""
        <div class="custom-card">
            <h2 style="color: #21808d; margin-bottom: 16px; font-size: clamp(18px, 4vw, 24px);">How it works</h2>
            <p style="line-height: 1.6; font-size: clamp(13px, 2vw, 16px);">Think of one of the animals below, and I'll try to guess it by asking simple yes/no questions about its characteristics. The system uses Prolog-based reasoning to eliminate possibilities and identify your animal!</p>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<h3 style='text-align: center; margin: 32px 0 20px 0; font-size: clamp(16px, 3vw, 20px);'>Available Animals</h3>", unsafe_allow_html=True)

        all_animals = get_all_animals(st.session_state.prolog)

        # Scrollable animal container
        st.markdown('<div class="animal-scroll-container">', unsafe_allow_html=True)

        # Produce columns 5 per row for animals
        cols = st.columns(5)
        for idx, animal_name in enumerate(all_animals):
            display_name = animal_name.capitalize() if isinstance(animal_name, str) else str(animal_name)
            if animal_name in ANIMAL_INFO:
                animal = ANIMAL_INFO[animal_name]
                with cols[idx % 5]:
                    st.markdown(f"""
                    <div class="animal-item">
                        <span class="animal-emoji">{animal['emoji']}</span>
                        <span class="animal-name">{display_name}</span>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                with cols[idx % 5]:
                    st.markdown(f"""
                    <div class="animal-item">
                        <span class="animal-emoji">🐾</span>
                        <span class="animal-name">{display_name}</span>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🚀 Start Quiz", key="start_btn", use_container_width=True):
            start_quiz()
            st.rerun()

# ---------------------------
# Quiz screen
# ---------------------------
elif st.session_state.screen == 'quiz':
    col_main, col_sidebar = st.columns([2, 1])

    with col_main:
        progress_percent = (st.session_state.current_question_index / len(QUESTIONS)) * 100

        col_prog, col_restart = st.columns([3, 1])
        with col_prog:
            st.markdown(f"<p style='color: #626c71; font-weight: 500; font-size: clamp(12px, 2vw, 14px);'>Question {st.session_state.current_question_index + 1} of {len(QUESTIONS)}</p>", unsafe_allow_html=True)
        with col_restart:
            if st.button("🔄 Restart", key="restart_btn"):
                start_quiz()
                st.rerun()

        st.markdown(f"""
        <div class="progress-container">
            <div class="progress-fill" style="width: {progress_percent}%;"></div>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.current_question_index < len(QUESTIONS):
            question = QUESTIONS[st.session_state.current_question_index]

            st.markdown(f"""
            <div class="question-card">
                <div class="question-text">{question['question']}</div>
            </div>
            """, unsafe_allow_html=True)

            col_yes, col_no = st.columns(2)
            with col_yes:
                if st.button("✅ Yes", key=f"yes_btn_{st.session_state.current_question_index}", use_container_width=True):
                    answer_question(True)
                    time.sleep(0.2)
                    st.rerun()
            with col_no:
                if st.button("❌ No", key=f"no_btn_{st.session_state.current_question_index}", use_container_width=True):
                    answer_question(False)
                    time.sleep(0.2)
                    st.rerun()
        else:
            # All questions asked; allow finish explicitly
            st.markdown("<div class='custom-card'><p style='text-align:center'>You've answered all questions.</p></div>", unsafe_allow_html=True)
            if st.button("🔍 Show Result", key="show_result_btn"):
                finish_quiz()
                st.rerun()

    with col_sidebar:
        st.markdown("""
        <div class="sidebar-card">
            <h3 style="color: #21808d; margin-bottom: 12px; font-size: clamp(16px, 3vw, 18px);">Possible Animals</h3>
        """, unsafe_allow_html=True)

        st.markdown(f"""
        <div class="remaining-count">
            <span style="font-size: clamp(20px, 4vw, 24px);">{len(st.session_state.possible_animals)}</span> remaining
        </div>
        """, unsafe_allow_html=True)

        all_animals = get_all_animals(st.session_state.prolog)
        for animal_name in all_animals:
            display_name = animal_name.capitalize() if isinstance(animal_name, str) else str(animal_name)
            if animal_name in ANIMAL_INFO:
                animal = ANIMAL_INFO[animal_name]
                is_eliminated = animal_name not in st.session_state.possible_animals
                class_name = "remaining-animal eliminated" if is_eliminated else "remaining-animal"
                st.markdown(f"""
                <div class="{class_name}">
                    <span class="animal-emoji">{animal['emoji']}</span>
                    <span>{display_name}</span>
                </div>
                """, unsafe_allow_html=True)
            else:
                is_eliminated = animal_name not in st.session_state.possible_animals
                class_name = "remaining-animal eliminated" if is_eliminated else "remaining-animal"
                st.markdown(f"""
                <div class="{class_name}">
                    <span class="animal-emoji">🐾</span>
                    <span>{display_name}</span>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

# ---------------------------
# Results screen
# ---------------------------
elif st.session_state.screen == 'results':
    animal = st.session_state.identified_animal

    st.markdown("""
    <div style="text-align: center; margin: 40px 0 20px 0;">
        <h1 style="font-size: clamp(28px, 6vw, 36px); color: #21808d;">🎉 Found it!</h1>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([0.5, 2, 0.5])
    with col2:
        st.markdown(f"""
        <div class="custom-card">
            <div class="result-emoji">{animal['emoji']}</div>
            <div class="result-name">{animal['name']}</div>
            <div class="result-description">{animal['description']}</div>
        </div>
        """, unsafe_allow_html=True)

        col_char, col_habitat = st.columns(2)

        with col_char:
            st.markdown("""
            <div class="custom-card">
                <h3 style="color: #21808d; margin-bottom: 16px; font-size: clamp(16px, 3vw, 18px);">Characteristics</h3>
            """, unsafe_allow_html=True)
            for char in animal.get('characteristics', []):
                st.markdown(f'<div class="characteristic-item">{char}</div>', unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

        with col_habitat:
            st.markdown(f"""
            <div class="custom-card">
                <h3 style="color: #21808d; margin-bottom: 16px; font-size: clamp(16px, 3vw, 18px);">Habitat</h3>
                <p style="line-height: 1.6; font-size: clamp(13px, 2vw, 16px);">{animal.get('habitat','Unknown')}</p>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("""
        <div class="custom-card">
            <h3 style="color: #21808d; margin-bottom: 16px; font-size: clamp(16px, 3vw, 18px);">Questions Asked</h3>
        """, unsafe_allow_html=True)

        for qa in st.session_state.questions_asked:
            answer_class = "summary-answer-yes" if qa['answer'] else "summary-answer-no"
            answer_text = "✅ Yes" if qa['answer'] else "❌ No"
            st.markdown(f"""
            <div class="summary-item">
                <span>{qa['question']}</span>
                <span class="{answer_class}">{answer_text}</span>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        col_play, col_home = st.columns(2)
        with col_play:
            if st.button("🔄 Play Again", key="play_again_btn", use_container_width=True):
                start_quiz()
                st.rerun()
        with col_home:
            if st.button("🏠 Home", key="home_btn", use_container_width=True):
                go_home()
                st.rerun()

# ---------------------------
# End of file
# ---------------------------
