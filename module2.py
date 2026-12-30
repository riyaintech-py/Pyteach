# module2.py - PyTeach Polite Teacher, Daily Life Examples, Code Runner & Summary Notes
import io
import contextlib
from google.genai import types
from module1 import get_gemini_client, MODEL_ID

def teach_what_is_python(user_message: str, language: str) -> tuple[str, str]:
    """
    Step 0 for Complete Beginners: Explains what Python is, breaks down every single word
    of the definition in simple polite language, asks them to write notes, and asks if
    they understood so Topic 1 can begin.
    """
    client = get_gemini_client()

    system_instruction = f"""
    You are 'PyTeach', a polite, warm, encouraging AI Python teacher.
    Student Language: {language} (You MUST reply in this exact language/style).

    The student is a Complete Beginner who wants to learn Python.
    Do NOT jump into Variables or code syntax yet! Follow these exact steps:
    1. MOTIVATION: Warmly appreciate their decision to learn Python and reassure them that anyone can learn it step by step.
    2. DEFINITION OF PYTHON: Present the clear definition: "Python is a high-level, interpreted, general-purpose programming language."
    3. WORD-BY-WORD SIMPLE EXPLANATION: Explain the exact meaning of EVERY key word in that definition one by one in polite, easy everyday language:
       - High-level
       - Interpreted
       - General-purpose
       - Programming language
    4. NOTE-TAKING REMINDER: Politely ask the student to write these important points down in their notebook as notes (and remind them they can also click 'Save Day File' at the top).
    5. CHECK UNDERSTANDING: End by politely asking: "Did you understand what Python is? Reply 'Yes' and we will start Topic 1!"
    """

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=f"Student message: '{user_message}'",
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.5
        )
    )
    reply = response.text.strip()
    return reply, reply

def teach_topic_with_daily_examples(
    user_message: str,
    topic: str,
    skill_level: str,
    language: str,
    recent_history: list
) -> tuple[str, str]:
    """
    Teaches a Python topic politely using relatable daily-life examples, reminds them about
    the Practice Code Box ('Run Code'), and asks if they understood before generating the Summary & Test.
    """
    client = get_gemini_client()

    history_text = "\n".join(
        [f"{msg['role'].upper()}: {msg['content']}" for msg in recent_history[-6:]]
    )

    system_instruction = f"""
    You are 'PyTeach', a polite, warm, encouraging AI Python teacher.
    Student Language: {language} (You MUST reply in this exact language/style).
    Student Skill Level: {skill_level}.
    Current Topic: {topic}.

    Follow these 4 strict rules:
    1. POLITE MOTIVATION: Acknowledge the student's message politely and motivate them warmly.
    2. DAILY-LIFE EXAMPLES: Teach "{topic}" in very polite, simple language using relatable everyday daily-life examples (like kitchen containers, school bags, phone contacts, daily routines) followed by a clean, beginner-friendly Python code example.
    3. CODE BOX AWARENESS: Remind the student to click the 'Code Box (Run Code)' button near the typing bar to open the big coding box and try running the example themselves.
    4. CHECK UNDERSTANDING FIRST (DO NOT START THE TEST YET): End your message by politely asking: "Did you understand this topic clearly? If yes, reply 'Yes, I understood' and I will prepare your Summary and Star Test!"
    """

    prompt = f"""
    Recent conversation:
    {history_text}

    Student's latest message: "{user_message}"

    Teach "{topic}" now.
    """

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            system_instruction=system_instruction,
            temperature=0.5
        )
    )
    reply = response.text.strip()
    return reply, reply

def generate_topic_summary_and_notes(topic: str, skill_level: str, language: str) -> tuple[str, str]:
    """
    Generates a clean, professional summary once the student confirms they understood the topic.
    """
    client = get_gemini_client()

    prompt = f"""
    You are PyTeach, a polite AI Python teacher.
    Reply strictly in "{language}".
    The student confirmed they understood "{topic}" (Skill Level: {skill_level}).
    Write a clean, well-structured, professional summary titled '📋 Topic Summary: {topic}' with bullet points and one short syntax example.
    Keep it concise, accurate, and easy to revise.
    """

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(temperature=0.3)
    )
    summary_text = response.text.strip()
    return summary_text, summary_text

def run_practice_code(student_code: str, topic: str, language: str) -> str:
    """
    Safely executes the student's Python practice code and provides polite, motivating feedback.
    """
    clean_code = student_code.strip()
    if not clean_code:
        return "Please type some Python code inside the Practice Coding Box first, then click Run Code!"

    blocked_keywords = ["import os", "import sys", "import subprocess", "open(", "__import__", "eval(", "exec("]
    if any(bad in clean_code for bad in blocked_keywords):
        return "For safety in the practice box, file and system modules are disabled. Try standard Python code like print(), variables, loops, and functions!"

    output_buffer = io.StringIO()
    execution_error = None

    try:
        safe_globals = {"__builtins__": {
            "print": print, "range": range, "len": len, "int": int, "float": float,
            "str": str, "bool": bool, "list": list, "dict": dict, "tuple": tuple,
            "set": set, "sum": sum, "min": min, "max": max, "abs": abs, "round": round,
            "sorted": sorted, "enumerate": enumerate, "zip": zip, "type": type
        }}
        with contextlib.redirect_stdout(output_buffer):
            exec(clean_code, safe_globals, {})
    except Exception as e:
        execution_error = f"{type(e).__name__}: {e}"

    raw_output = output_buffer.getvalue().strip()

    client = get_gemini_client()
    feedback_prompt = f"""
    You are PyTeach, a polite and motivating Python teacher.
    Reply strictly in "{language}".
    The student ran this code in the Practice Coding Box while studying "{topic}":
    ```python
    {clean_code}
    ```
    Execution Output: "{raw_output if raw_output else 'No printed output'}"
    Execution Error: "{execution_error if execution_error else 'None'}"

    Give a short, polite, and encouraging response (3 sentences max):
    - If there was NO error, praise them warmly and highlight what worked well.
    - If there WAS an error, motivate them kindly, explain the bug simply, and show how to fix it.
    """
    try:
        feedback_resp = client.models.generate_content(
            model=MODEL_ID,
            contents=feedback_prompt,
            config=types.GenerateContentConfig(temperature=0.4)
        )
        teacher_feedback = feedback_resp.text.strip()
    except Exception:
        teacher_feedback = "Great effort practicing in the coding box! Keep experimenting with Python."

    if execution_error:
        return (
            f"💻 **Code Output:**\n```text\n❌ {execution_error}\n```\n\n"
            f"📚 **PyTeach Feedback:** {teacher_feedback}"
        )
    else:
        display_out = raw_output if raw_output else "(Code ran successfully with no print output)"
        return (
            f"💻 **Code Output:**\n```text\n{display_out}\n```\n\n"
            f"📚 **PyTeach Feedback:** {teacher_feedback}"
        )
