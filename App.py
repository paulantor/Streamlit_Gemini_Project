import streamlit as st
from api import note_generate, audio_generate, quiz_generate
from PIL import Image
import json


def _parse_quiz_json(raw_text):
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if len(lines) >= 3:
            cleaned = "\n".join(lines[1:-1]).strip()
    return json.loads(cleaned)


if "generated_note" not in st.session_state:
    st.session_state.generated_note = None
if "audio_bytes" not in st.session_state:
    st.session_state.audio_bytes = None
if "quiz_data" not in st.session_state:
    st.session_state.quiz_data = None
if "quiz_error" not in st.session_state:
    st.session_state.quiz_error = None
if "quiz_submitted" not in st.session_state:
    st.session_state.quiz_submitted = False

st.title("Note Summary and Quiz Generator")
st.markdown("Upload 3 images to generate a summary and quiz.")
st.divider()

# Sidebar for all controls
with st.sidebar:
    st.header("Control")
    uploaded_files = st.file_uploader(
        "Upload Your Notes",
        type=["jpg", "jpeg", "png"],
        accept_multiple_files=True,
    )

    selected_options = st.selectbox(
        "Select Difficulty Level",
        options=["Easy", "Medium", "Hard"],
        index=None,
    )

    
    pressed= st.button("Generate Summary and Quiz",type="primary")

    pil_image = [Image.open(img) for img in uploaded_files] if uploaded_files else []

    if pil_image:
        if len(pil_image) > 3:
            st.warning("Please upload only 3 images.")
        else:
            st.header("Uploaded Images")
            col = st.columns(len(pil_image))

            for i, img in enumerate(pil_image):
                with col[i]:
                    st.image(img)


if pressed:
    if not uploaded_files:
        st.warning("Please upload at least one image.")
    elif len(pil_image) > 3:
        st.warning("Please upload only 3 images.")
    elif not selected_options:
        st.warning("Please select a difficulty level.")
    else:
        st.success("Generating summary and quiz...")
        st.session_state.quiz_submitted = False

        with st.spinner("Generating summary..."):
            st.session_state.generated_note = note_generate(pil_image)

        with st.spinner("Generating audio..."):
            audio_file = audio_generate(st.session_state.generated_note)
            st.session_state.audio_bytes = audio_file.getvalue()

        with st.spinner("Generating quiz..."):
            generate_quiz = quiz_generate(pil_image, selected_options)
            st.session_state.quiz_error = None
            try:
                parsed_quiz = _parse_quiz_json(generate_quiz)
                if "questions" in parsed_quiz:
                    st.session_state.quiz_data = parsed_quiz
                else:
                    st.session_state.quiz_data = None
                    st.session_state.quiz_error = "Quiz format is invalid."
            except json.JSONDecodeError:
                st.session_state.quiz_data = None
                st.session_state.quiz_error = generate_quiz

if st.session_state.generated_note:
    with st.container(border=True):
        st.subheader("Summary of Notes")
        st.markdown(st.session_state.generated_note)

if st.session_state.audio_bytes:
    with st.container(border=True):
        st.subheader("Audio Transcript")
        st.audio(st.session_state.audio_bytes, format="audio/mp3")

if st.session_state.quiz_data:
    with st.container(border=True):
        st.subheader("Quiz")
        questions = st.session_state.quiz_data["questions"]
        user_answers = []

        for index, question in enumerate(questions):
            st.markdown(f"**Q{index + 1}. {question['question']}**")
            selected_answer = st.radio(
                label="Select an option",
                options=question["options"],
                key=f"quiz_question_{index}",
                index=None,
                label_visibility="collapsed",
            )
            user_answers.append(selected_answer)

        if st.button("Submit Quiz", key="submit_quiz"):
            unanswered = [idx + 1 for idx, ans in enumerate(user_answers) if ans is None]
            if unanswered:
                st.warning(f"Please answer all questions first. Missing: {', '.join(map(str, unanswered))}")
            else:
                st.session_state.quiz_submitted = True

        if st.session_state.quiz_submitted:
            score = 0
            total_questions = len(questions)
            for index, question in enumerate(questions):
                if user_answers[index] == question["correct_answer"]:
                    score += 1

            percentage = (score / total_questions) * 100 if total_questions else 0
            st.success(f"Score: {score}/{total_questions}")
            st.info(f"Percentage: {percentage:.2f}%")

            for index, question in enumerate(questions):
                if user_answers[index] == question["correct_answer"]:
                    st.success(f"Q{index + 1}: Correct!")
                else:
                    st.error(
                        f"Q{index + 1}: Incorrect! The correct answer is: {question['correct_answer']}"
                    )

if st.session_state.quiz_error:
    with st.container(border=True):
        st.subheader("Quiz")
        st.markdown(st.session_state.quiz_error)
                