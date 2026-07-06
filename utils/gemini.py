import os
import json
import google.generativeai as genai
from dotenv import load_dotenv

# Load env variables from project root
load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env"))

# Configure API Key
api_key = os.getenv("GEMINI_API_KEY")
if api_key:
    genai.configure(api_key=api_key)

def get_gemini_model_name():
    """Get selected model from database settings or default to gemini-2.5-flash."""
    try:
        from database import get_settings
        settings = get_settings()
        return settings.get("ai_model", "gemini-2.5-flash")
    except Exception:
        return "gemini-2.5-flash"

def stream_tutor_response(prompt, context, history=None):
    """
    Stream response from AI Tutor context-locked to the student's uploaded notes.
    history: List of dicts with 'role' and 'content' keys.
    """
    if not api_key:
        yield "Error: Gemini API Key is not configured. Please set it up in the Settings."
        return

    model_name = get_gemini_model_name()
    
    # System prompt locking LLM to the context of the notes
    system_instruction = (
        "You are StudyMateAI, a premium personal AI Tutor. Your goal is to guide students on their uploaded notes.\n"
        "1. Answer questions STRICTLY based on the provided notes context below.\n"
        "2. If the answer cannot be found or inferred from the notes, respond with: "
        "'I can only answer questions related to your uploaded study notes. Please ask something relevant to them or upload new materials.'\n"
        "3. Keep the tone modern, supportive, encouraging, and clear (like a professional tutor).\n"
        "4. Format your output with beautiful Markdown (tables, lists, bold text, code blocks) to make reading delightful.\n"
        "5. Keep answers concise but comprehensive.\n\n"
        f"--- UPLOADED NOTES CONTEXT ---\n{context or 'No notes uploaded yet.'}"
    )

    try:
        model = genai.GenerativeModel(
            model_name=model_name,
            system_instruction=system_instruction
        )
        
        # Format conversation history for Gemini API
        contents = []
        if history:
            for h in history:
                role = "user" if h['role'] == "user" else "model"
                contents.append({"role": role, "parts": [h['content']]})
        
        contents.append({"role": "user", "parts": [prompt]})
        
        response = model.generate_content(contents, stream=True)
        for chunk in response:
            if chunk.text:
                yield chunk.text
    except Exception as e:
        yield f"An error occurred while calling the Gemini API: {str(e)}"

def generate_notes(context, note_type):
    """
    Generate study materials from context based on note_type.
    note_type: 'Summary', 'Detailed Notes', 'Revision Notes', 'One Page Summary',
               'Last Minute Revision Sheet', 'Bullet Notes', 'Mind Map Text'
    """
    if not api_key:
        return "Gemini API Key is not configured. Please add it in settings."

    model_name = get_gemini_model_name()
    model = genai.GenerativeModel(model_name=model_name)

    prompts = {
        "Summary": "Create a high-level summary highlighting the central themes, primary topics, and key takeaways.",
        "Detailed Notes": "Create a comprehensive, deeply detailed guide covering all aspects, definitions, and explanations found in the material. Structure it into logical sections.",
        "Revision Notes": "Generate active recall revision notes. Include key terms, concepts, definitions, and self-testing questions based on the content.",
        "One Page Summary": "Create a highly dense, extremely concise one-page summary containing only the absolute essentials and core relationships.",
        "Last Minute Revision Sheet": "Create a cheat sheet of quick reference definitions, primary formulas, list items, and high-yielding facts for last-minute cramming.",
        "Bullet Notes": "Outline the material cleanly using nested hierarchical markdown bullet points.",
        "Mind Map Text": "Create a clear text-based outline that maps nodes and subnodes of the concepts. Additionally, provide a copy-pasteable Mermaid.js flowchart code block representing this mind map (enclosed in ```mermaid code fences)."
    }

    style_prompt = prompts.get(note_type, "Summarize the notes.")
    
    prompt = (
        f"You are a master study assistant. Based on the following study text, generate {note_type}.\n"
        f"Instruction: {style_prompt}\n"
        "Ensure the output is clean, formatted beautifully in Markdown with appropriate headings, lists, bold keywords, and clean spacing.\n\n"
        f"--- STUDY MATERIAL ---\n{context}"
    )

    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error generating {note_type}: {str(e)}"

def generate_quiz(context, quiz_type, difficulty, num_questions=5):
    """
    Generate an interactive quiz in JSON format from context.
    """
    if not api_key:
        return {"questions": []}

    model_name = get_gemini_model_name()
    model = genai.GenerativeModel(model_name=model_name)

    prompt = (
        f"Based on the following notes context, generate a study quiz.\n"
        f"Parameters:\n"
        f"- Number of Questions: {num_questions}\n"
        f"- Type: {quiz_type} (MCQs, Short Answers, Long Answers, Mixed)\n"
        f"- Difficulty: {difficulty} (Easy, Medium, Hard)\n\n"
        "Output MUST be in raw JSON matching the schema below. Do not wrap in markdown tags or add extra text. "
        "For MCQ questions, options must contain exactly 4 options and correct_answer must match one of the options. "
        "For short/long answers, options should be empty [] and correct_answer should be the expected ideal model answer.\n\n"
        "JSON SCHEMA:\n"
        "{\n"
        "  \"questions\": [\n"
        "    {\n"
        "      \"id\": 1,\n"
        "      \"question\": \"Question text here?\",\n"
        "      \"type\": \"mcq\", // 'mcq', 'short', or 'long'\n"
        "      \"options\": [\"Option A\", \"Option B\", \"Option C\", \"Option D\"],\n"
        "      \"correct_answer\": \"Option A\"\n"
        "    }\n"
        "  ]\n"
        "}\n\n"
        f"--- STUDY MATERIAL CONTEXT ---\n{context}"
    )

    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error generating quiz: {e}")
        return {"questions": []}

def generate_flashcards(context, num_cards=8):
    """
    Generate study flashcards in JSON format from context.
    """
    if not api_key:
        return {"flashcards": []}

    model_name = get_gemini_model_name()
    model = genai.GenerativeModel(model_name=model_name)

    prompt = (
        f"Based on the following notes text, generate exactly {num_cards} study flashcards.\n"
        "Each flashcard must have a concise question on the front (question) and a clear, bite-sized answer on the back (answer).\n"
        "Output MUST be in raw JSON matching the schema below. Do not wrap in markdown tags or add extra text.\n\n"
        "JSON SCHEMA:\n"
        "{\n"
        "  \"flashcards\": [\n"
        "    {\n"
        "      \"question\": \"Question or term to define?\",\n"
        "      \"answer\": \"Concise definition or answer explanation.\"\n"
        "    }\n"
        "  ]\n"
        "}\n\n"
        f"--- STUDY MATERIAL CONTEXT ---\n{context}"
    )

    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error generating flashcards: {e}")
        return {"flashcards": []}

def generate_important_questions(context, category, num_questions=5):
    """
    Generate important questions grouped by category:
    category: '2 Marks', '5 Marks', '10 Marks', 'Viva Questions', 'Interview Questions', 'Previous Year Style Questions'
    """
    if not api_key:
        return {"questions": []}

    model_name = get_gemini_model_name()
    model = genai.GenerativeModel(model_name=model_name)

    prompt = (
        f"Generate {num_questions} important academic '{category}' study questions based on the following text.\n"
        "Include a description of key concepts or keywords expected in the answer to help students self-evaluate.\n"
        "Output MUST be in raw JSON matching the schema below. Do not wrap in markdown tags or add extra text.\n\n"
        "JSON SCHEMA:\n"
        "{\n"
        "  \"questions\": [\n"
        "    {\n"
        "      \"question\": \"Question text here?\",\n"
        "      \"points_to_include\": \"List of key points or concepts that should be included in the answer.\"\n"
        "    }\n"
        "  ]\n"
        "}\n\n"
        f"--- STUDY MATERIAL CONTEXT ---\n{context}"
    )

    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error generating important questions: {e}")
        return {"questions": []}

def generate_study_plan(subjects_list, exam_date, hours_per_day):
    """
    Generate a daily study plan schedule in JSON format.
    """
    if not api_key:
        return {"daily_schedule": [], "revision_plan": [], "weekly_goals": []}

    model_name = get_gemini_model_name()
    model = genai.GenerativeModel(model_name=model_name)

    prompt = (
        f"Create an optimal study planner for a student with the following configuration:\n"
        f"- Subjects to cover: {', '.join(subjects_list)}\n"
        f"- Exam Target Date: {exam_date}\n"
        f"- Study Hours Available Per Day: {hours_per_day} hours\n\n"
        "Output MUST be in raw JSON matching the schema below. Do not wrap in markdown tags or add extra text.\n"
        "Ensure the plan spans day-by-day until the exam date. Group the schedule logicaly, providing specific topics and study sessions.\n\n"
        "JSON SCHEMA:\n"
        "{\n"
        "  \"daily_schedule\": [\n"
        "    {\n"
        "      \"day\": \"Day 1\",\n"
        "      \"tasks\": [\n"
        "        {\n"
        "          \"time\": \"Morning Session (2 hours)\",\n"
        "          \"subject\": \"Subject Name\",\n"
        "          \"topic\": \"Specific chapter or concept to study\"\n"
        "        }\n"
        "      ]\n"
        "    }\n"
        "  ],\n"
        "  \"revision_plan\": [\n"
        "    \"Phase 1: Basic concept learning (Days 1-5)\",\n"
        "    \"Phase 2: Question solving and Active Recall (Days 6-10)\"\n"
        "  ],\n"
        "  \"weekly_goals\": [\n"
        "    \"Complete first 3 chapters of Subject X\",\n"
        "    \"Take 2 mock practice tests\"\n"
        "  ]\n"
        "}\n"
    )

    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error generating study plan: {e}")
        return {"daily_schedule": [], "revision_plan": [], "weekly_goals": []}

def evaluate_written_answers(questions, student_answers):
    """
    Evaluate student answers using Gemini API.
    questions: list of dicts of questions.
    student_answers: dict matching question ID (str) to student response.
    """
    if not api_key:
        return {"score": 0.0, "suggestions": "API Key missing.", "evaluations": []}

    model_name = get_gemini_model_name()
    model = genai.GenerativeModel(model_name=model_name)

    # Format the evaluation payload
    eval_payload = []
    for q in questions:
        q_id = str(q['id'])
        ans = student_answers.get(q_id, "")
        eval_payload.append({
            "id": q['id'],
            "question": q['question'],
            "type": q.get('type', 'mcq'),
            "options": q.get('options', []),
            "model_answer": q.get('correct_answer', ''),
            "student_answer": ans
        })

    prompt = (
        "You are an expert examiner. Evaluate the student's answers against the model answers.\n"
        "Input data is a list of question evaluation payloads:\n"
        f"{json.dumps(eval_payload, indent=2)}\n\n"
        "Your task is to grade the student's performance.\n"
        "1. For 'mcq' questions, verify if student_answer matches model_answer exactly. If yes, correct is true, score is 100. Else correct is false, score is 0.\n"
        "2. For 'short' and 'long' answers, evaluate the correctness of the student's answer. Give a score from 0 to 100. If the answer is correct or highly relevant, set correct to true.\n"
        "3. Compute the overall average score (0 to 100) across all questions.\n"
        "4. Provide constructive suggestions for weak areas and improvement.\n"
        "5. Output must be raw JSON matching the schema below. No markdown wrap.\n\n"
        "JSON SCHEMA:\n"
        "{\n"
        "  \"score\": 75.0, // overall average score\n"
        "  \"suggestions\": \"Feedback summary highlighting strong points and what to review.\",\n"
        "  \"evaluations\": [\n"
        "    {\n"
        "      \"id\": 1,\n"
        "      \"is_correct\": true,\n"
        "      \"score\": 100,\n"
        "      \"feedback\": \"Feedback explaining why this answer was correct/incorrect and suggesting improvements.\"\n"
        "    }\n"
        "  ]\n"
        "}\n"
    )

    try:
        response = model.generate_content(
            prompt,
            generation_config={"response_mime_type": "application/json"}
        )
        return json.loads(response.text)
    except Exception as e:
        print(f"Error grading quiz: {e}")
        return {"score": 0.0, "suggestions": f"Error grading: {e}", "evaluations": []}

