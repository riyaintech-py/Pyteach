# module3.py - PyTeach 10-Question Quiz Engine & Per-Question Star Evaluator
import json
from google.genai import types
from module1 import get_gemini_client, MODEL_ID

def generate_test_invite_line(topic: str, language: str) -> str:
    """Politely invites the student to solve the 10-question test to earn their Star rating."""
    client = get_gemini_client()
    prompt = f"""
    You are PyTeach, a polite AI Python teacher.
    Reply strictly in "{language}".
    Write 1 warm, polite sentence saying: "Since you understood {topic}, please solve this 10-question test below—each question has 1 Star (⭐), and I will give you your Star rating at the end!"
    """
    try:
        resp = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.4)
        )
        return resp.text.strip()
    except Exception:
        return f"Since you understood {topic}, please solve this 10-question test below to earn your Star rating (1 ⭐ per question)!"

def generate_ten_question_quiz(topic: str, skill_level: str, language: str) -> list:
    """
    Generates a 10-question multiple-choice quiz on the completed topic in the student's language.
    Each question is worth 1 Star (10 Stars total).
    """
    client = get_gemini_client()

    prompt = f"""
    You are Module 3 (the Quiz Master) of 'PyTeach'.
    Generate exactly 10 beginner-friendly multiple-choice questions to test the student on the Python topic: "{topic}".
    Student Skill Level: "{skill_level}".
    Language: "{language}" (Write the questions, options, and explanations in "{language}", keeping Python code snippets in standard Python).

    Rules:
    - Generate exactly 10 distinct questions progressing from easy to slightly challenging.
    - Each question must have 3 clear options: A, B, and C.
    - Each question is worth 1 Star (⭐).
    """

    schema = {
        "type": "ARRAY",
        "items": {
            "type": "OBJECT",
            "properties": {
                "question": {"type": "STRING"},
                "option_a": {"type": "STRING"},
                "option_b": {"type": "STRING"},
                "option_c": {"type": "STRING"},
                "correct_option": {"type": "STRING", "enum": ["A", "B", "C"]},
                "explanation": {"type": "STRING"}
            },
            "required": ["question", "option_a", "option_b", "option_c", "correct_option", "explanation"]
        }
    }

    response = client.models.generate_content(
        model=MODEL_ID,
        contents=prompt,
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            response_schema=schema,
            temperature=0.4
        )
    )
    questions = json.loads(response.text)
    return questions[:10]

def format_quiz_question(q_index: int, total_q: int, question_obj: dict, current_stars: int) -> str:
    """Formats a single quiz question cleanly for the chat screen."""
    star_bar = "⭐" * current_stars if current_stars > 0 else "0 Stars yet"
    return (
        f"📝 **Question {q_index + 1} of {total_q}** *(1 ⭐ | Earned: {star_bar})*\n\n"
        f"**{question_obj['question']}**\n\n"
        f"- **A)** {question_obj['option_a']}\n"
        f"- **B)** {question_obj['option_b']}\n"
        f"- **C)** {question_obj['option_c']}\n\n"
        f"*(Reply with **A**, **B**, or **C**)*"
    )

def evaluate_quiz_answer(
    user_answer: str,
    q_index: int,
    questions: list,
    current_stars: int,
    topic: str,
    language: str
) -> tuple[str, int, bool]:
    """
    Checks the student's answer for the current question, awards 1 Star if correct,
    motivates them politely, and either shows the next question or the final 10-Star scorecard.
    """
    cleaned = user_answer.strip().upper().replace(")", "").replace(".", "")
    if cleaned not in ["A", "B", "C"]:
        if cleaned.startswith("A"):
            cleaned = "A"
        elif cleaned.startswith("B"):
            cleaned = "B"
        elif cleaned.startswith("C"):
            cleaned = "C"
        else:
            return (
                "Please reply with **A**, **B**, or **C** to answer this question and earn your ⭐!",
                current_stars,
                False
            )

    current_q = questions[q_index]
    correct_opt = current_q["correct_option"].upper()
    is_correct = (cleaned == correct_opt)

    if is_correct:
        current_stars += 1
        feedback = (
            f"⭐ **+1 Star Earned! Correct!**\n"
            f"{current_q['explanation']}\n\n"
        )
    else:
        feedback = (
            f"💛 **Good try—keep learning!** The correct answer was **{correct_opt}**.\n"
            f"📖 **Why:** {current_q['explanation']}\n\n"
        )

    next_index = q_index + 1
    total_q = len(questions)

    if next_index >= total_q:
        final_stars_visual = "⭐" * current_stars if current_stars > 0 else "0 Stars"
        final_summary = _generate_final_motivation(current_stars, total_q, topic, language)
        full_final_msg = (
            f"{feedback}"
            f"---\n"
            f"🏆 **10-Question Test Completed on '{topic}'!**\n\n"
            f"**Your Star Rating:** **{current_stars} / {total_q} Stars** ({final_stars_visual})\n\n"
            f"{final_summary}"
        )
        return full_final_msg, current_stars, True

    next_q_text = format_quiz_question(next_index, total_q, questions[next_index], current_stars)
    return f"{feedback}---\n{next_q_text}", current_stars, False

def _generate_final_motivation(stars: int, total: int, topic: str, language: str) -> str:
    """Generates warm, personalized motivation based on the student's star count out of 10."""
    client = get_gemini_client()
    prompt = f"""
    You are PyTeach, a polite and encouraging AI Python teacher.
    Reply strictly in "{language}".
    The student just finished a {total}-question test on "{topic}" and earned {stars} out of {total} Stars (each question had 1 star).
    Write a warm, polite, motivating message (3 sentences max):
    - If stars <= 4: Encourage them gently, remind them that practice makes everything easy, and offer to explain "{topic}" again whenever they want.
    - If 5 <= stars <= 7: Praise their solid effort and encourage them to keep going.
    - If stars >= 8: Celebrate their achievement warmly and invite them to start the next Python topic or save their Day file!
    """
    try:
        resp = client.models.generate_content(
            model=MODEL_ID,
            contents=prompt,
            config=types.GenerateContentConfig(temperature=0.5)
        )
        return resp.text.strip()
    except Exception:
        return f"Wonderful effort completing the {topic} test with {stars}/{total} Stars! Ready for the next topic?"
