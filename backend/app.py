from flask import Flask,request,jsonify
from flask_cors import CORS
import sqlite3,random,re,requests
from monitor import analyze_base64

app=Flask(__name__)
CORS(app)

OPENROUTER_KEY="PASTE_NEW_KEY"


# ---------- DATABASE ----------
conn=sqlite3.connect("students.db",check_same_thread=False)
cur=conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS results(
id INTEGER PRIMARY KEY,
answer TEXT,
score INTEGER,
feedback TEXT,
fillers INTEGER
)
""")
conn.commit()


# ---------- FALLBACK QUESTIONS ----------
questions={
"HR":[
"Tell me about yourself",
"Why should we hire you?",
"What are your strengths?"
],

"TECH":[
"What is machine learning?",
"What is overfitting?",
"Explain Python decorators"
],

"CODE":[
"What is time complexity?",
"What is recursion?",
"Explain hash table"
]
}


# ---------- MEMORY ----------
last_score=60
last_answer=""


@app.route("/")
def home():
    return "Backend Running OK"


# =========================================================
# ADAPTIVE QUESTION
# =========================================================
@app.route("/adaptive-question/<round_name>")
def adaptive_question(round_name):

    global last_score,last_answer

    round_name=round_name.upper()
    fallback=random.choice(questions.get(round_name,questions["HR"]))

    difficulty="easy"
    if last_score>80: difficulty="hard"
    elif last_score>60: difficulty="medium"

    try:
        prompt=f"""
Generate ONE {difficulty} {round_name} interview question.
Previous answer: {last_answer}
Return ONLY the question.
"""

        res=requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization":f"Bearer {OPENROUTER_KEY}",
            "Content-Type":"application/json"
        },
        json={
            "model":"openai/gpt-4o-mini",
            "messages":[{"role":"user","content":prompt}],
            "temperature":0.7
        },timeout=12)

        data=res.json()

        if "choices" in data:
            q=data["choices"][0]["message"]["content"].strip()
            if len(q)>5:
                return jsonify({"question":q,"difficulty":difficulty})

    except:
        pass

    return jsonify({"question":fallback,"difficulty":"local"})


# =========================================================
# RESUME → CUSTOM QUESTION
# =========================================================
@app.route("/resume-question",methods=["POST"])
def resume_question():

    text=request.json.get("resume","")
    fallback="Tell me about your main project."

    try:

        prompt=f"""
You are a recruiter.

Generate ONE interview question based on this resume:

{text}

Return ONLY the question.
"""

        res=requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization":f"Bearer {OPENROUTER_KEY}",
            "Content-Type":"application/json"
        },
        json={
            "model":"openai/gpt-4o-mini",
            "messages":[{"role":"user","content":prompt}]
        },timeout=12)

        data=res.json()
        q=data["choices"][0]["message"]["content"]

        return jsonify({"question":q})

    except:
        return jsonify({"question":fallback})


# =========================================================
# ANSWER EVALUATION
# =========================================================
@app.route("/evaluate",methods=["POST"])
def evaluate():

    global last_score,last_answer

    ans=request.json.get("answer","")
    last_answer=ans

    filler_words=["uh","um","like","you know","actually"]
    filler_count=sum(ans.lower().count(w) for w in filler_words)

    fallback_score=min(len(ans.split())*3,100)
    feedback="Basic evaluation"

    try:

        prompt=f"""
Evaluate this interview answer.
Give Score: number out of 100 and short feedback.
Answer:{ans}
"""

        res=requests.post(
        "https://openrouter.ai/api/v1/chat/completions",
        headers={
            "Authorization":f"Bearer {OPENROUTER_KEY}",
            "Content-Type":"application/json"
        },
        json={
            "model":"openai/gpt-4o-mini",
            "messages":[{"role":"user","content":prompt}],
            "temperature":0.3
        },timeout=12)

        data=res.json()
        text=data["choices"][0]["message"]["content"]

        m=re.search(r'\d{1,3}',text)
        score=int(m.group()) if m else fallback_score
        feedback=text

    except:
        score=fallback_score

    last_score=score

    cur.execute(
        "INSERT INTO results(answer,score,feedback,fillers) VALUES(?,?,?,?)",
        (ans,score,feedback,filler_count)
    )
    conn.commit()

    return jsonify({
        "score":score,
        "feedback":feedback,
        "fillers":filler_count
    })


# =========================================================
# FINAL HIRING DECISION
# =========================================================
@app.route("/final-decision")
def final_decision():

    cur.execute("SELECT AVG(score) FROM results")
    avg=cur.fetchone()[0] or 0

    if avg>75: decision="HIRE"
    elif avg>55: decision="MAYBE"
    else: decision="REJECT"

    return jsonify({
        "average":round(avg,1),
        "decision":decision
    })


# =========================================================
# CAMERA MONITOR
# =========================================================
@app.route("/monitor",methods=["POST"])
def monitor():

    try:
        img=request.json["image"]
        return jsonify(analyze_base64(img))
    except:
        return jsonify({
            "faces":1,
            "confidence":50,
            "phone":False,
            "warning":None
        })


# =========================================================
# DASHBOARD
# =========================================================
@app.route("/dashboard")
def dashboard():

    cur.execute("""
    SELECT id,score,fillers,substr(answer,1,80)
    FROM results
    ORDER BY id DESC
    LIMIT 100
    """)

    rows=cur.fetchall()

    return jsonify([
        {"id":r[0],"score":r[1],"fillers":r[2],"preview":r[3]}
        for r in rows
    ])



app.run(debug=True)
