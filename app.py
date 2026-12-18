import streamlit as st
import json
import subprocess
from pathlib import Path


BASE_DIR = Path(__file__).parent
DATA_FILE = BASE_DIR / "study_data.json"
CSS_FILE = BASE_DIR / "style.css"
ENGINE_FILE = BASE_DIR / "study_engine"

st.set_page_config(
    page_title="StudyForge",
    page_icon="📘",
    layout="wide"
)


if CSS_FILE.exists():
    with open(CSS_FILE, "r", encoding="utf-8") as file:
        st.markdown(
            f"<style>{file.read()}</style>",
            unsafe_allow_html=True
        )


def load_data():
    if DATA_FILE.exists():
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as file:
                data = json.load(file)

            if isinstance(data, dict):
                data.setdefault("subjects", [])
                data.setdefault("flashcards", [])
                data.setdefault("history", [])
                return data

        except (json.JSONDecodeError, OSError):
            st.error("Your study data could not be read.")

    return {
        "subjects": ["Computer Science", "Mathematics", "English"],
        "flashcards": [
            {
                "subject": "Computer Science",
                "question": "What does CPU stand for?",
                "answer": "Central Processing Unit"
            },
            {
                "subject": "Computer Science",
                "question": "What is a variable?",
                "answer": "A named storage location for data"
            },
            {
                "subject": "Mathematics",
                "question": "What is 12 multiplied by 8?",
                "answer": "96"
            }
        ],
        "history": []
    }


def save_data():
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4)


data = load_data()


def run_cpp(action, first, second):
    try:
        result = subprocess.run(
            [
                str(ENGINE_FILE),
                action,
                str(first),
                str(second)
            ],
            capture_output=True,
            text=True,
            check=True,
            timeout=5
        )

        return result.stdout.strip()

    except (subprocess.SubprocessError, OSError):
        st.error(
            "The C++ study engine could not run. "
            "Please compile study_engine.cpp first."
        )
        return None


with st.sidebar:
    st.markdown("# 📘 StudyForge")
    st.caption("Your personal study companion")

    st.divider()

    st.markdown("### Your workspace")
    st.write(f"📚 Subjects: {len(data['subjects'])}")
    st.write(f"🗂️ Flashcards: {len(data['flashcards'])}")
    st.write(f"📝 Quizzes completed: {len(data['history'])}")

    st.divider()
    st.caption("Learn a little. Improve every day.")


st.markdown(
    """
    <div class="study-banner">
        <h1>Study smarter with StudyForge.</h1>
        <p>
            Organize your subjects, practice what you know,
            and build better study habits one session at a time.
        </p>
    </div>
    """,
    unsafe_allow_html=True
)

dashboard_tab, cards_tab, quiz_tab, subjects_tab = st.tabs(
    ["Dashboard", "Flashcards", "Take a Quiz", "My Subjects"]
)


with dashboard_tab:
    st.subheader("Your learning overview")

    total_cards = len(data["flashcards"])
    total_quizzes = len(data["history"])

    if total_quizzes:
        average_score = sum(
            item["score"] for item in data["history"]
        ) / total_quizzes
    else:
        average_score = 0

    col1, col2, col3 = st.columns(3)

    col1.metric("Subjects", len(data["subjects"]))
    col2.metric("Flashcards", total_cards)
    col3.metric("Average quiz score", f"{average_score:.1f}%")

    st.divider()

    st.subheader("Recent quiz results")

    if data["history"]:
        for item in reversed(data["history"][-5:]):
            st.markdown(
                f"""
                <div class="info-card">
                    <strong>{item['subject']}</strong>
                    <p>
                        Score: {item['score']:.1f}% ·
                        {item['correct']} of {item['total']} correct
                    </p>
                </div>
                """,
                unsafe_allow_html=True
            )
    else:
        st.info("Your quiz results will appear here after your first quiz.")

    st.subheader("Getting started")

    st.write("1. Add your subjects in My Subjects.")
    st.write("2. Create questions and answers in Flashcards.")
    st.write("3. Take a quiz to test your knowledge.")


with cards_tab:
    st.subheader("Your flashcard library")

    if data["subjects"]:
        with st.form("add_flashcard_form"):
            card_subject = st.selectbox(
                "Choose a subject",
                data["subjects"]
            )

            question = st.text_input("Question")
            answer = st.text_area("Answer")

            add_card = st.form_submit_button("Add Flashcard")

            if add_card:
                if question.strip() and answer.strip():
                    data["flashcards"].append({
                        "subject": card_subject,
                        "question": question.strip(),
                        "answer": answer.strip()
                    })

                    save_data()
                    st.success("Flashcard added!")
                    st.rerun()
                else:
                    st.warning("Please enter both a question and an answer.")
    else:
        st.info("Add a subject before creating flashcards.")

    st.divider()

    selected_subject = st.selectbox(
        "Filter flashcards",
        ["All Subjects"] + data["subjects"],
        key="card_filter"
    )

    filtered_cards = [
        card for card in data["flashcards"]
        if selected_subject == "All Subjects"
        or card["subject"] == selected_subject
    ]

    if filtered_cards:
        for number, card in enumerate(filtered_cards, start=1):
            with st.expander(
                f"{number}. {card['question']} — {card['subject']}"
            ):
                st.write("**Answer:**")
                st.write(card["answer"])
    else:
        st.info("No flashcards here yet. Add one above!")


with quiz_tab:
    st.subheader("Test your knowledge")

    if not data["subjects"]:
        st.info("Add a subject before starting a quiz.")

    else:
        quiz_subject = st.selectbox(
            "Choose your quiz subject",
            data["subjects"],
            key="quiz_subject"
        )

        quiz_cards = [
            card for card in data["flashcards"]
            if card["subject"] == quiz_subject
        ]

        if not quiz_cards:
            st.info(
                "There are no flashcards for this subject yet. "
                "Create some in the Flashcards tab."
            )

        else:
            st.write(
                f"You have {len(quiz_cards)} questions to practice."
            )

            with st.form("quiz_form"):
                answers = []

                for number, card in enumerate(quiz_cards, start=1):
                    st.markdown(f"**Question {number}**")
                    st.write(card["question"])

                    user_answer = st.text_input(
                        "Your answer",
                        key=f"quiz_answer_{number}_{quiz_subject}"
                    )

                    answers.append(user_answer)

                submitted = st.form_submit_button("Submit Quiz")

                if submitted:
                    correct = 0
                    wrong = 0

                    for index, card in enumerate(quiz_cards):
                        user_answer = answers[index].strip().lower()
                        correct_answer = card["answer"].strip().lower()

                        if user_answer == correct_answer:
                            correct += 1
                        else:
                            wrong += 1

                    score_result = run_cpp(
                        "score",
                        correct,
                        len(quiz_cards)
                    )

                    priority_result = run_cpp(
                        "priority",
                        wrong,
                        len(quiz_cards)
                    )

                    if (
                        score_result is not None
                        and priority_result is not None
                    ):
                        score = float(score_result)
                        priority = int(priority_result)

                        data["history"].append({
                            "subject": quiz_subject,
                            "correct": correct,
                            "total": len(quiz_cards),
                            "score": score,
                            "review_priority": priority
                        })

                        save_data()

                        st.session_state["last_result"] = {
                            "subject": quiz_subject,
                            "correct": correct,
                            "total": len(quiz_cards),
                            "score": score,
                            "priority": priority,
                            "answers": [
                                {
                                    "question": card["question"],
                                    "correct_answer": card["answer"],
                                    "your_answer": answers[index]
                                }
                                for index, card in enumerate(quiz_cards)
                            ]
                        }

            if "last_result" in st.session_state:
                result = st.session_state["last_result"]

                if result["subject"] == quiz_subject:
                    st.divider()
                    st.subheader("Your quiz results")

                    st.metric(
                        "Your score",
                        f"{result['score']:.1f}%"
                    )

                    st.progress(result["score"] / 100)

                    st.write(
                        f"You answered {result['correct']} out of "
                        f"{result['total']} questions correctly."
                    )

                    if result["score"] >= 80:
                        st.success("Great work! You know this material well.")
                    elif result["score"] >= 50:
                        st.info("Good effort! Review a few answers and try again.")
                    else:
                        st.warning(
                            "Keep practicing. Review the answers below "
                            "and give it another try."
                        )

                    st.markdown("### Review your answers")

                    for item in result["answers"]:
                        st.markdown(f"**{item['question']}**")
                        st.write(f"Your answer: {item['your_answer'] or 'No answer'}")
                        st.write(f"Correct answer: {item['correct_answer']}")
                        st.divider()

                    st.caption(
                        f"C++ review-priority score: {result['priority']}/100. "
                        "Higher scores indicate more questions to review."
                    )



with subjects_tab:
    st.subheader("Manage your subjects")

    with st.form("add_subject_form"):
        new_subject = st.text_input("New subject name")
        add_subject = st.form_submit_button("Add Subject")

        if add_subject:
            if not new_subject.strip():
                st.warning("Please enter a subject name.")

            elif new_subject.strip() in data["subjects"]:
                st.warning("This subject already exists.")

            else:
                data["subjects"].append(new_subject.strip())
                save_data()
                st.success("Subject added!")
                st.rerun()

    st.divider()
    st.markdown("### Your current subjects")

    if data["subjects"]:
        for subject in data["subjects"]:
            card_count = sum(
                1 for card in data["flashcards"]
                if card["subject"] == subject
            )

            st.markdown(
                f"""
                <div class="info-card">
                    <h3>📘 {subject}</h3>
                    <p>{card_count} flashcards</p>
                </div>
                """,
                unsafe_allow_html=True
            )
    else:
        st.info("You have not added any subjects yet.")
