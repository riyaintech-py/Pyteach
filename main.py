# main.py - PyTeach Main Application
import streamlit as st
import module1
import module2
import module3

# 1. Page Configuration (Three Stacked Books Logo & Title)
st.set_page_config(
    page_title="PyTeach - Free AI Python Teacher",
    page_icon="📚",
    layout="centered"
)

# 2. Strictly Two-Color Theme: Pure White (#FFFFFF) & Dark Brown (#3E2723)
st.markdown("""
    <style>
    /* Pure White Main Background */
    .stApp {
        background-color: #FFFFFF;
        color: #3E2723;
    }

    /* Dark Brown Text on White Screen */
    h1, h2, h3, h4, p, div, span, label, li {
        color: #3E2723 !important;
    }

    /* Chat Message Containers */
    [data-testid="stChatMessage"] {
        background-color: #FFFFFF;
        border: 1.5px solid #3E2723;
        border-radius: 12px;
        padding: 12px;
        margin-bottom: 10px;
    }

    /* Large Practice Coding Box TextArea (Dark Brown Box with White Text) */
    .stTextArea textarea {
        background-color: #3E2723 !important;
        color: #FFFFFF !important;
        caret-color: #FFFFFF !important;
        font-family: 'Courier New', monospace !important;
        font-size: 15px !important;
        border-radius: 10px !important;
        border: 1.5px solid #3E2723 !important;
    }
    .stTextArea textarea::placeholder {
        color: #E0D6D3 !important;
    }

    /* All Buttons & Download Buttons (Dark Brown Button with White Text) */
    .stButton > button, .stDownloadButton > button {
        background-color: #3E2723 !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.45rem 1rem !important;
        font-weight: 600 !important;
    }
    .stButton > button p, .stDownloadButton > button p,
    .stButton > button span, .stDownloadButton > button span {
        color: #FFFFFF !important;
    }

    /* File Uploader Styling */
    [data-testid="stFileUploader"] section {
        background-color: #FFFFFF !important;
        border: 1.5px dashed #3E2723 !important;
        border-radius: 10px !important;
    }

    /* Bottom Chat Typing Bar */
    [data-testid="stChatInput"] {
        background-color: #FFFFFF !important;
    }

    /* Dark Brown Typing Box with White Text */
    [data-testid="stChatInput"] textarea {
        background-color: #3E2723 !important;
        color: #FFFFFF !important;
        caret-color: #FFFFFF !important;
        border-radius: 10px !important;
    }
    [data-testid="stChatInput"] textarea::placeholder {
        color: #E0D6D3 !important;
    }

    /* Dark Brown Send Button with White Send Icon */
    [data-testid="stChatInput"] button {
        background-color: #3E2723 !important;
        color: #FFFFFF !important;
        border-radius: 8px !important;
    }
    [data-testid="stChatInput"] button svg {
        fill: #FFFFFF !important;
    }
    </style>
""", unsafe_allow_html=True)

# 3. Header with Three Stacked Books Logo (Clean English UI, no creator name shown on screen)
st.markdown("<h1 style='text-align: center; margin-bottom: 0;'>📚 PyTeach</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align: center; font-size: 14px; margin-top: 4px;'>Your Free AI Python Teacher</p>", unsafe_allow_html=True)
st.markdown("<hr style='border: 1px solid #3E2723; margin-top: 6px; margin-bottom: 10px;'>", unsafe_allow_html=True)

# 4. Short-Term Session Memory Initialization
if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": module1.INITIAL_GREETING}
    ]
if "language" not in st.session_state:
    st.session_state.language = "English"
if "day_number" not in st.session_state:
    st.session_state.day_number = 1
if "current_topic" not in st.session_state:
    st.session_state.current_topic = "What is Python"
if "completed_topics" not in st.session_state:
    st.session_state.completed_topics = []
if "skill_level" not in st.session_state:
    st.session_state.skill_level = "Unknown"
if "awaiting_skill_level" not in st.session_state:
    st.session_state.awaiting_skill_level = False
if "intro_python_done" not in st.session_state:
    st.session_state.intro_python_done = False
if "quiz_active" not in st.session_state:
    st.session_state.quiz_active = False
if "quiz_questions" not in st.session_state:
    st.session_state.quiz_questions = []
if "quiz_index" not in st.session_state:
    st.session_state.quiz_index = 0
if "quiz_stars" not in st.session_state:
    st.session_state.quiz_stars = 0
if "study_notes" not in st.session_state:
    st.session_state.study_notes = ""
if "last_practice_code" not in st.session_state:
    st.session_state.last_practice_code = ""
if "loaded_file_id" not in st.session_state:
    st.session_state.loaded_file_id = None
if "show_code_box" not in st.session_state:
    st.session_state.show_code_box = False

def add_to_short_term_memory(role: str, content: str):
    """Keeps short-term session memory lightweight and fast."""
    st.session_state.messages.append({"role": role, "content": content})
    if len(st.session_state.messages) > 14:
        st.session_state.messages = [st.session_state.messages[0]] + st.session_state.messages[-12:]

# 5. Top Bar: Save Day File & Load Previous Day File (All UI labels in English)
col_save, col_load = st.columns([1, 1])

with col_save:
    day_file_content = module1.build_day_progress_file(
        day_number=st.session_state.day_number,
        language=st.session_state.language,
        skill_level=st.session_state.skill_level,
        current_topic=st.session_state.current_topic,
        completed_topics=st.session_state.completed_topics,
        quiz_stars=st.session_state.quiz_stars,
        study_notes=st.session_state.study_notes,
        practice_code=st.session_state.last_practice_code
    )
    st.download_button(
        label=f"💾 Save Day {st.session_state.day_number} File",
        data=day_file_content,
        file_name=f"PyTeach_Day_{st.session_state.day_number}.txt",
        mime="text/plain",
        use_container_width=True
    )

with col_load:
    with st.popover("📂 Load Day File", use_container_width=True):
        uploaded_day_file = st.file_uploader(
            "Upload your previous PyTeach Day file (.txt)",
            type=["txt"],
            key="day_file_uploader"
        )
        if uploaded_day_file is not None and uploaded_day_file.file_id != st.session_state.loaded_file_id:
            raw_text = uploaded_day_file.read().decode("utf-8", errors="ignore")
            parsed_state = module1.parse_day_progress_file(raw_text)
            st.session_state.loaded_file_id = uploaded_day_file.file_id
            st.session_state.day_number = parsed_state["next_day"]
            st.session_state.language = parsed_state["language"]
            st.session_state.skill_level = parsed_state["skill_level"]
            st.session_state.completed_topics = parsed_state["completed_topics"]
            st.session_state.current_topic = parsed_state["next_topic"]
            st.session_state.intro_python_done = True
            st.session_state.awaiting_skill_level = False
            st.session_state.quiz_active = False

            welcome_back_msg = module1.generate_day_resume_greeting(
                day_number=st.session_state.day_number,
                completed_topics=st.session_state.completed_topics,
                next_topic=st.session_state.current_topic,
                language=st.session_state.language
            )
            add_to_short_term_memory("assistant", welcome_back_msg)
            st.rerun()

# 6. Display Chat Messages
for msg in st.session_state.messages:
    avatar = "📚" if msg["role"] == "assistant" else "🧑‍💻"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

# 7. Practice Code Box Toggle & Large Code Editor Near the Send Area
code_col1, code_col2 = st.columns([1, 3])
with code_col1:
    if st.button("💻 Code Box", use_container_width=True):
        st.session_state.show_code_box = not st.session_state.show_code_box
    st.markdown("<p style='text-align:center; font-size:12px; margin-top:-6px; font-weight:bold;'>Run Code</p>", unsafe_allow_html=True)

if st.session_state.show_code_box:
    st.markdown("**💻 Practice Coding Box (Write your Python code below and click Run Code):**")
    practice_code = st.text_area(
        label="Practice Coding Box",
        placeholder="# Write your Python code here...\nprint('Hello Python!')",
        height=200,
        label_visibility="collapsed"
    )
    if st.button("▶ Run Code"):
        st.session_state.last_practice_code = practice_code
        with st.spinner("Running your Python code..."):
            code_feedback = module2.run_practice_code(
                student_code=practice_code,
                topic=st.session_state.current_topic,
                language=st.session_state.language
            )
        add_to_short_term_memory("assistant", code_feedback)
        st.rerun()

# 8. Bottom Typing Box & Send Button
user_input = st.chat_input("Type your message here...")

if user_input:
    add_to_short_term_memory("user", user_input)

    with st.spinner("PyTeach is thinking..."):
        routing = module1.analyze_student_input(
            user_message=user_input,
            current_topic=st.session_state.current_topic,
            skill_level=st.session_state.skill_level,
            awaiting_skill_level=st.session_state.awaiting_skill_level,
            intro_python_done=st.session_state.intro_python_done,
            quiz_active=st.session_state.quiz_active
        )

        st.session_state.language = routing.get("language", st.session_state.language)
        intent = routing.get("intent", "TEACH_TOPIC")
        detected_topic = routing.get("topic", st.session_state.current_topic)

        if intent == "CREATOR_INFO":
            reply = module1.generate_creator_reply(language=st.session_state.language)

        elif intent == "ANSWER_QUIZ":
            reply, updated_stars, is_finished = module3.evaluate_quiz_answer(
                user_answer=user_input,
                q_index=st.session_state.quiz_index,
                questions=st.session_state.quiz_questions,
                current_stars=st.session_state.quiz_stars,
                topic=st.session_state.current_topic,
                language=st.session_state.language
            )
            st.session_state.quiz_stars = updated_stars
            if is_finished:
                st.session_state.quiz_active = False
                if st.session_state.current_topic not in st.session_state.completed_topics:
                    st.session_state.completed_topics.append(st.session_state.current_topic)
            else:
                st.session_state.quiz_index += 1

        elif intent == "UNDERSTOOD_START_TEST":
            summary_text, clean_notes = module2.generate_topic_summary_and_notes(
                topic=st.session_state.current_topic,
                skill_level=st.session_state.skill_level if st.session_state.skill_level != "Unknown" else "Complete Beginner",
                language=st.session_state.language
            )
            st.session_state.study_notes = clean_notes

            questions = module3.generate_ten_question_quiz(
                topic=st.session_state.current_topic,
                skill_level=st.session_state.skill_level if st.session_state.skill_level != "Unknown" else "Complete Beginner",
                language=st.session_state.language
            )
            st.session_state.quiz_questions = questions
            st.session_state.quiz_index = 0
            st.session_state.quiz_stars = 0
            st.session_state.quiz_active = True

            first_q = module3.format_quiz_question(0, len(questions), questions[0], 0)
            intro_line = module3.generate_test_invite_line(
                topic=st.session_state.current_topic,
                language=st.session_state.language
            )
            reply = f"{summary_text}\n\n---\n{intro_line}\n\n{first_q}"

        elif intent == "ASK_SKILL":
            st.session_state.awaiting_skill_level = True
            reply = module1.generate_skill_check_question(language=st.session_state.language)

        elif intent == "SET_SKILL":
            st.session_state.skill_level = routing.get("detected_skill", "Complete Beginner")
            st.session_state.awaiting_skill_level = False

            if st.session_state.skill_level == "Complete Beginner" and not st.session_state.intro_python_done:
                st.session_state.current_topic = "What is Python"
                reply, notes = module2.teach_what_is_python(
                    user_message=user_input,
                    language=st.session_state.language
                )
                st.session_state.study_notes = notes
            else:
                st.session_state.intro_python_done = True
                st.session_state.current_topic = "Topic 1: Variables in Python"
                reply, notes = module2.teach_topic_with_daily_examples(
                    user_message=user_input,
                    topic=st.session_state.current_topic,
                    skill_level=st.session_state.skill_level,
                    language=st.session_state.language,
                    recent_history=st.session_state.messages
                )
                st.session_state.study_notes = notes

        elif intent == "START_TOPIC_ONE":
            st.session_state.intro_python_done = True
            if "What is Python" not in st.session_state.completed_topics:
                st.session_state.completed_topics.append("What is Python")
            st.session_state.current_topic = "Topic 1: Variables in Python"
            reply, notes = module2.teach_topic_with_daily_examples(
                user_message=user_input,
                topic=st.session_state.current_topic,
                skill_level=st.session_state.skill_level if st.session_state.skill_level != "Unknown" else "Complete Beginner",
                language=st.session_state.language,
                recent_history=st.session_state.messages
            )
            st.session_state.study_notes = notes

        elif intent == "OFF_TOPIC":
            reply = module1.generate_off_topic_reply(language=st.session_state.language)

        else:
            if detected_topic and detected_topic != st.session_state.current_topic and detected_topic != "What is Python":
                st.session_state.current_topic = detected_topic
                st.session_state.quiz_active = False
                st.session_state.quiz_questions = []
                st.session_state.quiz_stars = 0

            reply, notes = module2.teach_topic_with_daily_examples(
                user_message=user_input,
                topic=st.session_state.current_topic,
                skill_level=st.session_state.skill_level if st.session_state.skill_level != "Unknown" else "Complete Beginner",
                language=st.session_state.language,
                recent_history=st.session_state.messages
            )
            st.session_state.study_notes = notes

    add_to_short_term_memory("assistant", reply)
    st.rerun()
