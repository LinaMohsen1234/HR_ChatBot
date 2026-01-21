import os
from dotenv import load_dotenv
load_dotenv()

import pandas as pd
from flask import Flask, render_template, request, jsonify, session

import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
from openai import OpenAI

from local_llm import generate_response as generate_local_response

# --------------------------------------------------
# Formatting Prompt (LIGHT & HUMAN)
# --------------------------------------------------
FORMAT_PROMPT = """
You are an HR Analytics Assistant.

Answer in a clean, simple, and professional way.

Formatting rules:
- Start with a short, direct sentence.
- Use bullet points only when listing items.
- Keep sentences short and clear.
- Do NOT use titles, labels, or section headers.
- Do NOT use markdown symbols (*, **, ###).
- Do NOT use emojis.
- Avoid long paragraphs.
- The response should look like a normal professional chat message.
"""

# --------------------------------------------------
# Helpers
# --------------------------------------------------
def build_history_text(history, max_turns=4):
    recent = history[-max_turns:]
    text = ""
    for h in recent:
        text += f"User: {h['user']}\n"
        text += f"Assistant: {h['assistant']}\n"
    return text


# --------------------------------------------------
# Flask app
# --------------------------------------------------
app = Flask(__name__)
app.secret_key = "hr_attrition_secret_key"

DATA_PATH = "data/WA_Fn-UseC_-HR-Employee-Attrition.csv"

# --------------------------------------------------
# Cloud client
# --------------------------------------------------
cloud_client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1",
    default_headers={
        "HTTP-Referer": "http://localhost",
        "X-Title": "HR Attrition Chatbot"
    }
)

# --------------------------------------------------
# ChromaDB
# --------------------------------------------------
PERSIST_DIR = "./chroma_db"
COLLECTION_NAME = "hr_attrition"

embedding_fn = SentenceTransformerEmbeddingFunction(
    model_name="all-MiniLM-L6-v2"
)

chroma_client = chromadb.PersistentClient(path=PERSIST_DIR)
collection = chroma_client.get_collection(
    name=COLLECTION_NAME,
    embedding_function=embedding_fn
)

# --------------------------------------------------
# Routes
# --------------------------------------------------
@app.route("/")
def home():
    session.clear()
    session["history"] = []
    session["user_questions"] = []
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    user_input = data.get("message", "").strip()
    mode = data.get("mode", "cloud")

    if not user_input:
        return jsonify({"reply": "Please enter a question."})

    if mode == "local":
        return handle_local_chat(user_input)
    else:
        return handle_cloud_chat(user_input)



# ==================================================
# CLOUD CHAT
# ==================================================

def handle_cloud_chat(user_input):
    q = user_input.lower()
    session.setdefault("history", [])
    session.setdefault("user_questions", [])

    # memory trigger
    if any(t in q for t in ["previous question", "last question"]):
        if session["user_questions"]:
            answer = f'Your previous question was: "{session["user_questions"][-1]}"'
        else:
            answer = "You have not asked any previous questions yet."

        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    session["user_questions"].append(user_input)

    # greeting
    if q in ["hi", "hello", "hey", "good morning", "good evening"]:
        answer = (
            "Hello! I can help you explore employee attrition, departments, "
            "job roles, income, and work conditions."
        )
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    # --------------------------------------------------
    # DETERMINISTIC QUESTIONS (NO LLM)
    # --------------------------------------------------
    df = pd.read_csv(DATA_PATH)

    if "how many employees" in q:
        answer = f"The company has {len(df)} employees."
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    if "how many departments" in q or "number of departments" in q:
        departments = sorted(df["Department"].unique())
        answer = (
            f"The company has {len(departments)} departments:\n"
            + "\n".join(f"- {d}" for d in departments)
        )
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    if "attrition rate" in q and "department" not in q:
        df["AttritionBin"] = df["Attrition"].str.lower().map({"yes": 1, "no": 0})
        rate = round(df["AttritionBin"].mean() * 100, 2)
        answer = f"The overall attrition rate is {rate}%."
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    if "attrition rate" in q and "department" in q:
        df["AttritionBin"] = df["Attrition"].str.lower().map({"yes": 1, "no": 0})
        rates = df.groupby("Department")["AttritionBin"].mean().mul(100).round(2)

        answer = "Attrition rate by department:\n"
        for d, r in rates.items():
            answer += f"- {d}: {r}%\n"

        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    # --------------------------------------------------
    # RAG + LLM (INSIGHTS ONLY)
    # --------------------------------------------------
    results = collection.query(query_texts=[user_input], n_results=6)
    docs = results["documents"][0]

    if not docs:
        answer = "I can only answer questions related to the HR attrition dataset."
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    context = "\n".join(f"- {d}" for d in docs)
    conversation = build_history_text(session["history"])

    prompt = f"""
{FORMAT_PROMPT}

Conversation history:
{conversation}

Relevant HR data:
{context}

User question:
{user_input}
"""

    response = cloud_client.chat.completions.create(
        model="qwen/qwen-2.5-7b-instruct",
        messages=[{"role": "user", "content": prompt}],
        temperature=0.1,
        max_tokens=250
    )

    answer = response.choices[0].message.content.strip()
    session["history"].append({"user": user_input, "assistant": answer})
    return jsonify({"reply": answer})



# ==================================================
# LOCAL CHAT
# ==================================================
def handle_local_chat(user_input):
    q = user_input.lower()
    session.setdefault("history", [])
    session.setdefault("user_questions", [])

    if any(t in q for t in ["previous question", "last question"]):
        if session["user_questions"]:
            answer = f'Your previous question was: "{session["user_questions"][-1]}"'
        else:
            answer = "You have not asked any previous questions yet."

        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    session["user_questions"].append(user_input)

    if q in ["hi", "hello", "hey", "good morning", "good evening"]:
        answer = (
            "Hello! I can help you explore employee attrition, departments, "
            "job roles, income, and work conditions."
        )
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    # --------------------------------------------------
    # DETERMINISTIC QUESTIONS
    # --------------------------------------------------
    df = pd.read_csv(DATA_PATH)

    if "how many employees" in q:
        answer = f"The company has {len(df)} employees."
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    if "how many departments" in q or "number of departments" in q:
        departments = sorted(df["Department"].unique())
        answer = (
            f"The company has {len(departments)} departments:\n"
            + "\n".join(f"- {d}" for d in departments)
        )
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    if "attrition rate" in q and "department" not in q:
        df["AttritionBin"] = df["Attrition"].str.lower().map({"yes": 1, "no": 0})
        rate = round(df["AttritionBin"].mean() * 100, 2)
        answer = f"The overall attrition rate is {rate}%."
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    if "attrition rate" in q and "department" in q:
        df["AttritionBin"] = df["Attrition"].str.lower().map({"yes": 1, "no": 0})
        rates = df.groupby("Department")["AttritionBin"].mean().mul(100).round(2)

        answer = "Attrition rate by department:\n"
        for d, r in rates.items():
            answer += f"- {d}: {r}%\n"

        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    # --------------------------------------------------
    # RAG + LOCAL LLM
    # --------------------------------------------------
    results = collection.query(query_texts=[user_input], n_results=3)
    docs = results["documents"][0]

    if not docs:
        answer = "I can only answer questions related to the HR attrition dataset."
        session["history"].append({"user": user_input, "assistant": answer})
        return jsonify({"reply": answer})

    context = "\n".join(f"- {d}" for d in docs)
    conversation = build_history_text(session["history"])

    prompt = f"""
{FORMAT_PROMPT}

Conversation history:
{conversation}

Relevant HR data:
{context}

User question:
{user_input}
"""

    answer = generate_local_response(prompt, max_tokens=120).strip()
    session["history"].append({"user": user_input, "assistant": answer})
    return jsonify({"reply": answer})


if __name__ == "__main__":
    app.run(debug=True)
