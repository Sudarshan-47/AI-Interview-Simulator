🤖 AI Interview Simulator
An AI-powered mock interview system that evaluates candidates in real time using
🧠 Natural Language AI
🎤 Voice recognition
📷 Computer Vision confidence tracking
Built for hackathons, placements, and real interview preparation.

🚀 Live Features
✅ Adaptive AI interviewer (questions change based on performance)
✅ Voice-based answering (no typing required)
✅ Real-time confidence detection using webcam
✅ Filler word detection ("uh", "um", "like")
✅ Multi-round interviews (HR + Technical + Coding)
✅ GPT-based answer evaluation
✅ Recruiter-style final selection result
✅ Resume upload → personalized questions
✅ Live camera monitoring for interview integrity

🧠 How It Works

Candidate starts interview
AI asks adaptive questions
Candidate answers using voice or typing
System analyzes:


Answer quality using AI
Confidence using facial tracking
Communication using filler detection


Final recruiter-style decision generated


🏗️ Tech Stack
🎨 Frontend

React.js
Web Speech API (voice recognition)
Webcam API + Canvas

⚙️ Backend

Python Flask API
SQLite database

🤖 AI & Computer Vision

OpenRouter GPT models (question generation + evaluation)
MediaPipe + OpenCV (face detection & confidence estimation)


📂 Project Structure
AI-Interview
│
├── frontend/        # React UI
├── backend/         # Flask server
└── README.md

💻 Installation
1️⃣ Clone repository
git clone https://github.com/YOUR_USERNAME/AI-Interview-Simulator.git

2️⃣ Backend setup
cd backend
pip install flask flask-cors requests mediapipe opencv-python
python app.py

3️⃣ Frontend setup
cd frontend
npm install
npm run dev

🎯 Usage

Open browser → http://localhost:5173
Allow microphone + camera
Start interview
Answer questions
View recruiter-style final result


🏆 Why This Project Matters
Most students only practice theoretical questions.
This system provides:
✔ Real interview environment
✔ AI-driven feedback
✔ Confidence monitoring
✔ Communication analysis
Helping students prepare for placements realistically.

👨‍💻 Author
Sudarshan Pesingi
AIML Student

⭐ If you like this project, consider starring the repository!
