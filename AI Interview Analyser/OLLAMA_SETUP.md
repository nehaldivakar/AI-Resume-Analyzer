# Ollama Setup Guide - AI Interview Analyser

This guide explains how to set up and use Ollama for dynamic AI-powered question generation.

## What Changed

The interview system has been upgraded from **static JSON questions** to **AI-generated questions** using Ollama LLM.

### New Components:
- ✅ `backenddemo/services/question_generator.py` - Generates questions using Ollama
- ✅ `backenddemo/data/knowledge_base.json` - Structured knowledge for all roles/languages/levels
- ✅ Updated `interview_service.py` - Uses dynamic generation instead of static questions
- ✅ Updated `requirements.txt` - Added ollama package

## Step-by-Step Setup

### 1. Install Ollama

1. **Download Ollama**: Visit https://ollama.ai and download for your OS (Windows, Mac, or Linux)
2. **Run the installer** and follow the setup wizard
3. **Verify installation**: Open PowerShell and run:
   ```powershell
   ollama --version
   ```

### 2. Download an LLM Model

Ollama requires a local LLM model. Here are recommended options:

**Option A: Mistral (Recommended - Lightweight & Fast)**
```powershell
ollama pull mistral
```

**Option B: Neural Chat (Alternative - Good quality)**
```powershell
ollama pull neural-chat
```

**Option C: Llama 2 (More capable - Heavier)**
```powershell
ollama pull llama2
```

> Note: First pull takes 5-10 minutes depending on model size. Mistral is ~4GB, Llama 2 is ~3.8GB.

### 3. Update Python Dependencies

In the `backenddemo` folder:

```powershell
# Windows
pip install -r requirements.txt

# Or manually install ollama
pip install ollama
```

### 4. Update Question Generator (Optional)

If you want to use a different model, edit `backenddemo/services/question_generator.py`:

```python
# Line ~29: Change the model name
response = requests.post(
    OLLAMA_API,
    json={
        "model": "mistral",  # Change this to your model: "neural-chat", "llama2", etc
        # ... rest of config
    }
)
```

## Running the System

### Start Ollama Server

Open a **new PowerShell window** and run:

```powershell
ollama serve
```

Or if using the Desktop app, it may run automatically in the background.

Check if it's running:
```powershell
curl http://localhost:11434/api/generate -d '{"model":"mistral","prompt":"Hi"}'
```

### Start Backend Server

In another PowerShell window, go to `backenddemo` folder:

```powershell
python -m uvicorn main:app --reload --port 5000
```

You should see:
```
INFO:     Uvicorn running on http://127.0.0.1:5000
```

### Open Frontend

Open `frontend UI UX/advanced.html` in your browser

## How It Works

### Question Generation Flow

1. **User selects** role, language, level in frontend
2. **Frontend calls** `POST /interview/start` with selection
3. **Backend calls** `generate_question()` in `question_generator.py`
4. **Question generator**:
   - Loads knowledge base data for that role/language/level
   - Creates a prompt with topics, keywords, concepts
   - Sends prompt to Ollama API on `http://localhost:11434`
   - Ollama (running locally) generates a relevant question
   - Returns question with hints back to frontend
5. **Frontend displays** the AI-generated question
6. **User answers** and submits
7. **Backend evaluates** answer using NLP service
8. **Cycle repeats** for next question

### Data Flow

```
Frontend (advanced.html)
  ↓ POST /interview/start
Backend (main.py)
  ↓ interview_service.start_interview()
Question Generator (question_generator.py)
  ├ Load: knowledge_base.json
  ├ Build: prompt with topics/keywords
  ↓ HTTP POST to Ollama API
Local Ollama Server (ollama serve)
  ├ Model: mistral/neural-chat/llama2
  ↓ Generate: contextual question
Backend receives AI-generated question
  ↓ Return to Frontend
Frontend displays question to user
```

## Features

### ✅ What Works Now

- **Dynamic Generation**: Questions created on-the-fly, not static
- **Role-Specific**: Different questions for each job role
- **Language-Specific**: Customized to programming language
- **Level-Appropriate**: Beginner, intermediate, advanced questions differ
- **Context-Aware**: Uses knowledge base topics/keywords/concepts
- **Hint Generation**: Automatically generates helpful hints per question
- **Fallback**: If Ollama fails, system falls back to static questions

### 🎯 Supported Roles & Languages

See `backenddemo/data/knowledge_base.json` for full list:

- **software_engineer**: python, javascript, java, cpp, csharp, go, rust
- **data_scientist**: python, r, sql
- **frontend_developer**: javascript, typescript
- **backend_developer**: python, javascript, java
- **devops_engineer**: bash, python
- **full_stack_developer**: javascript, python

Each role supports 3 difficulty levels: **beginner**, **intermediate**, **advanced**

## Troubleshooting

### "Ollama is not running" Error

**Problem**: Backend can't connect to Ollama
```
Error: Ollama is not running. Start it with: ollama run mistral
```

**Solution**:
1. Open PowerShell and run: `ollama serve`
2. Wait for it to print: `Listening on 127.0.0.1:11434`
3. Retry your interview in the frontend

### "Model not found" Error

**Problem**: You haven't downloaded a model yet

**Solution**:
```powershell
ollama pull mistral
# Or your preferred model
```

### Slow Question Generation

**Problem**: Taking >10 seconds to generate a question

**Reasons**:
- First question generation is slower (model loading)
- Heavier models (llama2) are slower than mistral
- System resources limited

**Solution**:
- Use Mistral (fastest)
- Wait for first question (subsequent are faster)
- Check system RAM is available

### Questions Not Relevant

**Problem**: Generated questions don't match role/language

**Reasons**:
- Knowledge base topics/keywords need refinement
- LLM model quality varies
- Prompt could be improved

**Solution**:
- Edit `backenddemo/data/knowledge_base.json` to add better topics/keywords
- Try different model: `ollama pull neural-chat`
- Edit the prompt in `question_generator.py` line ~30

## Configuration Options

### Adjust Generation Settings

Edit `backenddemo/services/question_generator.py`:

```python
response = requests.post(
    OLLAMA_API,
    json={
        "model": "mistral",          # Model name
        "prompt": prompt,            # Question prompt
        "stream": False,             # Don't stream responses
        "temperature": 0.7,          # Randomness: 0.0=deterministic, 1.0=random
        "top_p": 0.9,               # Diversity: lower=focused, higher=diverse
    },
    timeout=30                       # Seconds to wait for response
)
```

### Adjust Number of Questions Per Interview

Edit `backenddemo/services/interview_service.py` line ~82:

```python
def start_interview(..., num_questions: int = 10):  # Change from 10 to desired number
```

## Performance Tips

1. **Mistral model** (default) is fastest (~2-5 seconds per question)
2. **Neural-chat** is balanced (quality & speed)
3. **Llama2** is most capable but slowest (~10+ seconds)
4. First question is slower (model loads), subsequent are faster
5. Keep at least 4GB free RAM for comfortable operation

## Next Steps

1. ✅ Download and run Ollama
2. ✅ Install a model (mistral recommended)
3. ✅ Start Ollama server: `ollama serve`
4. ✅ Install Python packages: `pip install -r requirements.txt`
5. ✅ Start backend: `python -m uvicorn main:app --port 5000`
6. ✅ Open frontend: `frontend UI UX/advanced.html`
7. ✅ Start interview - questions are now AI-generated!

## API Reference

### Generate Single Question
```python
from services.question_generator import generate_question

q = generate_question(
    role="software_engineer",
    language="python",
    level="beginner"
)
# Returns: {"type": "descriptive", "question": "...", "hints": [...]}
```

### Generate Batch
```python
from services.question_generator import generate_batch_questions

queries = generate_batch_questions(
    role="software_engineer",
    language="python", 
    level="intermediate",
    count=5  # Generate 5 questions
)
```

## Advanced: Use Different LLM

Want to use OpenAI, HuggingFace, or another LLM instead of Ollama?

1. Update `question_generator.py` to call your API
2. Update the model/API endpoint in config
3. Make sure response format matches expected structure
4. Test with `/interview/start` endpoint

The knowledge base structure supports any LLM backend!

---

**Version**: 1.0  
**Last Updated**: Now  
**Status**: ✅ Ready to Use
