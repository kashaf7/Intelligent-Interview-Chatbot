# 🤖 Intelligent Interview Chatbot

An AI-powered interview simulation platform that conducts technical and HR interviews, evaluates candidate answers using the Google Gemini API, provides personalized feedback, calculates performance scores, and generates a final interview decision.

---

## 📌 Project Overview

The **Intelligent Interview Chatbot** simulates a realistic interview experience for candidates preparing for job interviews.

The chatbot conducts multiple interview rounds and uses Gemini AI to evaluate candidate responses based on the selected job role and expected concepts.

At the end of the interview, the system generates a comprehensive report containing:

- Technical performance
- HR performance
- Overall score
- Strengths
- Areas for improvement
- Question-wise scores
- Final interview decision

---

## ✨ Features

### 🎯 Interview Setup

- Candidate name
- Target job role
- Experience level
- Role-specific interview questions

### 💻 Technical Round

- 3 technical questions
- AI-powered answer evaluation
- Question-wise scoring
- Concept-based evaluation
- Personalized feedback

### 👔 HR Round

- 2 HR questions
- Communication evaluation
- AI-generated feedback
- Individual scoring

### 🤖 Gemini AI Evaluation

Google Gemini API evaluates candidate responses and provides:

- Score
- Strengths
- Areas for improvement
- Concept coverage
- Detailed feedback

### 📊 Final Interview Report

The final report displays:

- Technical Score
- HR Score
- Overall Score
- Technical Average
- HR Average
- Strengths
- Areas for Improvement
- Final Decision

---

## 🎯 Automated Decision System

| Decision | Requirements |
|---|---|
| 🟢 Selected | Overall ≥ 80%, Technical ≥ 7/10, HR ≥ 7/10 |
| 🟡 Shortlisted | Overall ≥ 65%, Technical ≥ 6/10, HR ≥ 6/10 |
| 🔴 Better Luck Next Time | Below the required thresholds |

---

## 🏗️ Application Workflow

```text
Start Interview
       │
       ▼
Candidate & Role Selection
       │
       ▼
Technical Question 1
       │
       ▼
Gemini AI Evaluation
       │
       ▼
Technical Question 2
       │
       ▼
Gemini AI Evaluation
       │
       ▼
Technical Question 3
       │
       ▼
Technical Round Summary
       │
       ▼
HR Question 1
       │
       ▼
Gemini AI Evaluation
       │
       ▼
HR Question 2
       │
       ▼
Gemini AI Evaluation
       │
       ▼
Final Interview Report
       │
       ▼
Selection Decision
