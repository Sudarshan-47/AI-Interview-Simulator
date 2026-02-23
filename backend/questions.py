import random
@app.route("/")
def home():
    return "AI Interview Backend Running"

qs=[
"Explain machine learning.",
"What is Python used for?",
"Tell me about your strengths.",
"Explain OOP concepts.",
"What is overfitting?"
]

def get_question():
    return random.choice(qs)