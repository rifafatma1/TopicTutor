# 📒 TopicTutor — AI-Powered MCQ Platform

![Python](https://img.shields.io/badge/Python-3.11-blue?style=flat-square&logo=python)
![Flask](https://img.shields.io/badge/Flask-3.x-black?style=flat-square&logo=flask)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791?style=flat-square&logo=postgresql)
![Gemini](https://img.shields.io/badge/Google%20Gemini-AI-orange?style=flat-square&logo=google)
![Deployed on Render](https://img.shields.io/badge/Deployed-Render-46E3B7?style=flat-square&logo=render)

> **TopicTutor** is an AI-powered quiz platform that generates personalised MCQs on any topic — with timed tests, analytics, math rendering, and a clean exam-focused UI.

---

## 🚀 Live Demo

🔗 [topictutor.onrender.com](https://topictutor.onrender.com) *(may take 30s to wake up on free tier)*

---

## ✨ Features

- 🤖 **AI Question Generation** — Uses Google Gemini to generate MCQs on any topic instantly
- 📊 **Analytics Dashboard** — Track accuracy, streaks, time per question, and topic-wise progress
- ⏱️ **Timed Test Mode** — Global countdown + per-question timer with visual warnings
- 🧮 **Math Rendering** — KaTeX support for equations and symbols (`$x^2 + 1$` renders beautifully)
- 🎯 **Difficulty Levels** — Easy, Medium, Hard — student picks before the quiz starts
- 🔐 **User Authentication** — Register, login, and secure sessions
- 📄 **Document Upload** *(coming soon)* — Upload your own notes/PYQs and get a quiz generated from them
- 🎨 **Custom Theme** — Exam-focused dark UI, easy on the eyes for long study sessions

---

## 🛠️ Tech Stack

| Layer | Technology |
|---|---|
| Backend | Python, Flask |
| Database | PostgreSQL |
| AI | Google Gemini API |
| Frontend | HTML, CSS, Vanilla JS |
| Math | KaTeX |
| Auth | Flask-Login, Bcrypt |
| Deployment | Render |

---

## 📸 Screenshots

> Coming soon — project actively in development.

---

## ⚙️ Local Setup

Follow these steps to run TopicTutor on your machine:

### 1. Clone the repo

```bash
git clone https://github.com/rifafatma1/TopicTutor.git
cd topictutor
```

### 2. Create a virtual environment

```bash
python -m venv venv
source venv/bin/activate       # Mac/Linux
venv\Scripts\activate          # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the root folder:

```env
SECRET_KEY=your_secret_key
DATABASE_URL=postgresql://username:password@localhost/topictutor
GEMINI_API_KEY=your_gemini_api_key
```

### 5. Set up the database

```bash
python create_db.py
```

### 6. Run the app

```bash
flask run
```

Visit `http://localhost:5000` 🎉

---

## 🗺️ Roadmap

- [x] AI MCQ generation via Gemini
- [x] User auth (register/login)
- [x] Timed quiz with per-question timer
- [x] Analytics dashboard
- [x] KaTeX math rendering
- [ ] Upload notes/PYQs → auto-generate quiz from your own docs
- [ ] Subject & exam type onboarding before quiz
- [ ] Leaderboard & competitive mode
- [ ] Mobile app (React Native)

---

## 📁 Project Structure

```
topictutor/
├── static/
│   ├── home.css
│   ├── quiz.css
│   ├── dashboard.css
│   └── style.css
├── templates/
│   ├── index.html
│   ├── quiz.html
│   ├── dashboard.html
│   ├── analytics.html
│   ├── login.html
│   ├── register.html
│   ├── test_results.html
│   └── difficulty.html
├── app.py
├── create_db.py
├── requirements.txt
└── .env
```

---

## 🤝 Contributing

Pull requests are welcome! For major changes, open an issue first to discuss what you'd like to change.

1. Fork the repo
2. Create your branch (`git checkout -b feature/your-feature`)
3. Commit your changes (`git commit -m 'add: your feature'`)
4. Push to the branch (`git push origin feature/your-feature`)
5. Open a Pull Request

---

## 👤 Author

**Rifa Fatma**

[![GitHub](https://img.shields.io/badge/GitHub-rifafatma1-black?style=flat-square&logo=github)](https://github.com/rifafatma1)

---

## 📄 License

This project is for portfolio purposes only. Please do not copy or reuse the code without permission.

---

> *Built with ☕ and way too many practice problems.*
