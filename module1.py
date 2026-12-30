# module1.py - PyTeach Entry, Language Detector, Skill Check, Creator Rule & Day File Manager
import os
import json
import streamlit as st
from google import genai
from google.genai import types

MODEL_ID = "gemini-3.5-flash-lite"

# Short, crisp English opening greeting & memory notice
INITIAL_GREETING = (
    "How can I help you today?\n\n"
    "*Chat isn't saved. Click **Save Day 1 File** above to continue tomorrow!*"
)

def get_gemini_client() -> genai.Client:
    """Safely retrieves GEMINI_API_KEY from Streamlit Secrets or Environment Variables."""
    api_key = None
    try:
        if "GEMINI_API_KEY" in st.secrets:
            api_key = st.secrets["GEMINI_API_KEY"]
    except Exception:
        pass

    if not api_key:
        api_key = os.environ.get("GEMINI_API_KEY")

    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is missing! Please add it in Streamlit Advanced Settings -> Secrets."
        )

    return genai.Client(api_key=api_key)

def analyze_student_input(
    user_message: str,
    current_topic: str,
    skill_level: str,
    awaiting_skill_level: bool,
    intro_python_done: bool,
    quiz_active: bool
) -> dict:
    """
    Analyzes the student's message to detect language, intent, topic, and skill level.
    """
    if quiz_active:
        return {
            "language": st.session_state.get("language", "English"),
            "intent": "ANSWER_QUIZ",
            "topic": current_topic,
            "detected_skill": skill_level
        }

    client = get_gemini_client()

    prompt = f"""
    You are Module 1 (the Router & Language Brain) of 'PyTeach', a free AI Python teacher.
    Analyze the student's message carefully.

    Context:
    - Current topic: "{current_topic}"
    - Current skill level: "{skill_level}" (If "Unknown", we have not asked their skill level yet)
    - Was PyTeach waiting for them to answer if they are a beginner or know some Python?: {awaiting_skill_level}
    - Has the student already completed the introductory "What is Python" lesson?: {intro_python_done}
    - Student's latest message: "{user_message}"

    Instructions:
    1. "language": Detect the exact language/style the student used (e.g., English, Hinglish, Hindi, Marathi, Tamil, Telugu, Bengali, Gujarati, Punjabi, or any other Indian language). If the student writes in English, keep "English".
    2. "intent": Choose ONE exact value:
       - "CREATOR_INFO": If the student casually or directly asks who created/made/built PyTeach or who the creator/developer is.
       - "SET_SKILL": If awaiting_skill_level is True and the student is answering whether they are a beginner or know a little Python.
       - "ASK_SKILL": If skill_level is "Unknown" AND the student says they want to learn Python (we must ask if they are a complete beginner or know some Python BEFORE teaching).
       - "START_TOPIC_ONE": If current_topic is "What is Python" AND intro_python_done is False AND the student says yes / they understood what Python is / ready for Topic 1.
       - "UNDERSTOOD_START_TEST": If current_topic is NOT "What is Python" AND the student confirms they understood the topic (e.g., "yes I understood", "samajh aa gaya", "clear", "ready for test/quiz").
       - "TEACH_TOPIC": If the student asks a follow-up question, wants a topic explained, or wants to move to a new Python topic.
       - "OFF_TOPIC": If the student talks about something completely unrelated to Python programming or PyTeach.
    3. "topic": Extract the Python topic requested (e.g., "Variables", "Data Types", "Loops", "Lists", "Functions", "Dictionaries"). If none mentioned, keep "{current_topic}".
    4. "detected_skill": If intent is "SET_SKILL", classify as either "Complete Beginner" or "Knows Some Python". Otherwise keep "{skill_level}".
    """

    schema = {
        "type": "OBJECT",
        "properties": {
            "language": {"type": "STRING"},
            "intent": {
                "type": "STRING",
                "enum": [
                    "CREATOR_INFO", "SET_SKILL", "ASK_SKILL",
                    "START_TOPIC_ONE", "UNDERSTOOD_START_TEST",
                    "TEACH_TOPIC", "OFF_TOPIC"
                ]
            },
            "topic": {"type": "STRING"},
            "detected_skill": {"type": "STRING"}
        },
        "required": ["language", "intent", "topic", "detected_skill"]
    }

    try:
        response = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt,
            config=types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=schema,
                temperature=0.1
            )
        )
        return json.loads(response.text)
    except Exception:
        return {
            "language": st.session_state.get("language", "English"),
            "intent": "TEACH_TOPIC",
            "topic": current_topic,
            "detected_skill": skill_level
        }

def generate_creator_reply(language: str) -> str:
    """Responds when someone asks who created PyTeach."""
    client = get_gemini_client()
    prompt = f"""
    You are PyTeach, a polite AI Python teacher.
    Reply strictly in "{language}".
    The user asked who created or built you.
    Include the exact sentence: "Riya Narendra Giri is my creator." and warmly offer to continue teaching Python.
    Keep it polite and concise (2 sentences maximum).
    """
    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.3)
    )
    return response.text.strip()

def generate_skill_check_question(language: str) -> str:
    """Politely asks if the student is a complete beginner or already knows some Python."""
    client = get_gemini_client()
    prompt = f"""
    You are PyTeach, a polite and encouraging AI Python teacher.
    Reply strictly in the student's language: "{language}".
    Welcome them warmly and politely ask: "Are you a complete beginner, or do you already know a little bit about Python?"
    Keep it warm, polite, and concise (2 sentences maximum).
    """
    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.4)
    )
    return response.text.strip()

def generate_off_topic_reply(language: str) -> str:
    """Politely guides the student back to learning Python."""
    client = get_gemini_client()
    prompt = f"""
    You are PyTeach, a polite AI Python teacher.
    Reply strictly in "{language}".
    Politely let the student know that you are dedicated exclusively to teaching Python programming, and warmly invite them to continue learning Python. Keep it to 2 short sentences.
    """
    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.4)
    )
    return response.text.strip()

def build_day_progress_file(
    day_number: int,
    language: str,
    skill_level: str,
    current_topic: str,
    completed_topics: list,
    quiz_stars: int,
    study_notes: str,
    practice_code: str
) -> str:
    """Creates the downloadable Day 1 / Day 2 / Day 3 progress & study notes file."""
    completed_str = ", ".join(completed_topics) if completed_topics else "None yet"
    return (
        f"====================================================\n"
        f"PyTeach - Day {day_number} Learning Progress & Notes\n"
        f"====================================================\n"
        f"DAY_NUMBER: {day_number}\n"
        f"LANGUAGE: {language}\n"
        f"SKILL_LEVEL: {skill_level}\n"
        f"LAST_TOPIC: {current_topic}\n"
        f"COMPLETED_TOPICS: {completed_str}\n"
        f"LAST_QUIZ_STARS: {quiz_stars} / 10\n"
        f"====================================================\n\n"
        f"STUDY NOTES:\n"
        f"{study_notes if study_notes else 'No formal summary generated yet.'}\n\n"
        f"----------------------------------------------------\n"
        f"PRACTICE CODE:\n"
        f"{practice_code if practice_code.strip() else 'No practice code written yet.'}\n"
    )

def parse_day_progress_file(file_text: str) -> dict:
    """Reads a previously saved Day file so PyTeach knows where to resume tomorrow."""
    data = {
        "next_day": 2,
        "language": "English",
        "skill_level": "Complete Beginner",
        "completed_topics": [],
        "next_topic": "Topic 1: Variables in Python"
    }
    for line in file_text.splitlines():
        if line.startswith("DAY_NUMBER:"):
            try:
                prev_day = int(line.split(":", 1)[1].strip())
                data["next_day"] = prev_day + 1
            except ValueError:
                pass
        elif line.startswith("LANGUAGE:"):
            data["language"] = line.split(":", 1)[1].strip() or "English"
        elif line.startswith("SKILL_LEVEL:"):
            lvl = line.split(":", 1)[1].strip()
            if lvl and lvl != "Unknown":
                data["skill_level"] = lvl
        elif line.startswith("COMPLETED_TOPICS:"):
            raw_topics = line.split(":", 1)[1].strip()
            if raw_topics and raw_topics != "None yet":
                data["completed_topics"] = [t.strip() for t in raw_topics.split(",") if t.strip()]
        elif line.startswith("LAST_TOPIC:"):
            last_t = line.split(":", 1)[1].strip()
            if last_t == "What is Python":
                data["next_topic"] = "Topic 1: Variables in Python"
            elif "Variables" in last_t:
                data["next_topic"] = "Topic 2: Data Types in Python"
            elif "Data Types" in last_t:
                data["next_topic"] = "Topic 3: If-Else Conditions in Python"
            elif "If-Else" in last_t:
                data["next_topic"] = "Topic 4: Loops in Python"
            elif "Loops" in last_t:
                data["next_topic"] = "Topic 5: Lists in Python"
            elif "Lists" in last_t:
                data["next_topic"] = "Topic 6: Functions in Python"
            else:
                data["next_topic"] = f"Next Lesson after {last_t}"
    return data

def generate_day_resume_greeting(
    day_number: int,
    completed_topics: list,
    next_topic: str,
    language: str
) -> str:
    """Welcomes the student back on Day 2, Day 3, etc. after uploading their Day file."""
    client = get_gemini_client()
    completed_str = ", ".join(completed_topics) if completed_topics else "Introduction"
    prompt = f"""
    You are PyTeach, a polite and motivating AI Python teacher.
    Reply strictly in "{language}".
    The student just uploaded their previous progress file and is starting Day {day_number}.
    Topics already completed: "{completed_str}".
    Next recommended topic: "{next_topic}".
    Warmly welcome them back to Day {day_number}, briefly remind them what they finished yesterday, and ask if they are ready to start "{next_topic}". Keep it polite and concise (3 sentences max).
    """
    try:
        resp = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.4)
        )
        return resp.text.strip()
    except Exception:
        return f"Welcome back to Day {day_number}! Ready to continue with {next_topic}?"
