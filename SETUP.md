# AI Voice Assistant - Complete Setup Guide

Yeh guide aapko poora project locally chalane ki step-by-step instructions aur commands provide karegi.

---

## 1. Zaroori Requirements (Prerequisites)
Is project ko chalane ke liye aapke system me yeh cheezein install honi chahiye:
- **Node.js (v18+)**: Mobile app run karne ke liye. (Download: nodejs.org)
- **Python (v3.10 to v3.13)**: Backend server run karne ke liye. (Download: python.org)
- **Docker Desktop**: MongoDB aur Redis ko bina kisi manual configuration ke chalane ke liye. (Download: docker.com)
- **OpenAI API Key**: OpenAI dashboard se ek secret key (`sk-...`) chahiye hogi AI responses ke liye.

---

## 2. Environment Setup (Keys daalna)

Backend chalane se pehle aapko `.env` file set karni hogi:
1. `d:\Assistance\voice-assistant-backend` folder me jayen.
2. `.env.example` file ko copy karke `.env` naam ki nayi file banayein.
3. `.env` file me line no 37 par apna asli OpenAI API key daalein:
   `OPENAI_API_KEY="sk-xxxxxxxxxxxxxxxxx"`

---

## 3. Database Commands (Terminal 1)
Database (MongoDB & Redis) ko start karne ke liye:

```bash
cd d:\Assistance\voice-assistant-backend

# Docker ke through databases ko background me start karne ke liye:
docker compose up -d

# Jab project band karna ho toh:
docker compose down
```

---

## 4. Backend Server Commands (Terminal 2)
Python backend server chalane ke liye:

```bash
cd d:\Assistance\voice-assistant-backend

# 1. Virtual Environment banayein (taaki packages globally mess up na hon)
python -m venv venv

# 2. Virtual Environment ko Activate karein (Windows ke liye)
.\venv\Scripts\activate

# 3. Zaroori packages install karein
pip install -r requirements.txt

# 4. Backend Server Start karein
uvicorn main:app --reload

# (Optional) API Tests run karne ke liye:
pytest -v
```
*(Backend start hone ke baad aap `http://localhost:8000/docs` par jakar API ko browser me dekh sakte hain)*

---

## 5. Mobile App Commands (Terminal 3)
Expo Frontend chalane ke liye:

```bash
cd d:\Assistance\voice-assistant-mobile

# 1. NPM packages (libraries) install karein
npm install

# 2. Expo server start karein
npx expo start
```
*(Expo start hone ke baad aap `w` press karke web par, ya Expo Go app download karke QR code scan karke apne phone me app chala sakte hain).*
