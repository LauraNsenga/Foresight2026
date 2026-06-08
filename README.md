# 🩺 Women's Cancer Detection App

An AI-powered tool for early detection of breast, cervical, and uterine cancers.
Users can upload medical images OR fill a symptom questionnaire — the app returns
a pretrained model prediction + a plain-language explanation from Claude.

## Tech Stack
- **Frontend**: React + Tailwind CSS
- **Backend**: FastAPI (Python)
- **Image Model**: HuggingFace pretrained CNN
- **LLM**: Claude Sonnet (Anthropic API)

## Project Structure
```
her-sight-2026/
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── routers/
│   │   ├── image.py         # Image upload & analysis endpoint
│   │   └── symptoms.py      # Symptom questionnaire endpoint
│   ├── services/
│   │   ├── model_service.py # HuggingFace model inference
│   │   └── llm_service.py   # Claude explanation generation
│   └── requirements.txt
├── frontend/
│   └── src/
│       ├── components/      # Reusable UI components
│       ├── pages/           # App pages
│       └── hooks/           # Custom React hooks
└── README.md
```

## Setup

### Backend
```bash
cd backend
pip install -r requirements.txt
cp .env.example .env        # Add your ANTHROPIC_API_KEY
uvicorn main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

## Key Learning Concepts
- **FastAPI**: Modern Python web framework. Async by default, auto-generates docs at /docs
- **HuggingFace pipeline**: Lets you load pretrained models in 2 lines of code
- **Claude API**: You send a prompt, it returns an explanation
- **CORS**: Why the backend needs to allow requests from the frontend (different ports)
