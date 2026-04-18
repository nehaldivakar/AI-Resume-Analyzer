# Resume Analyzer + AI Interviewer

A full-stack Resume Analyzer and AI Interviewer web application built with Node.js, Express, MongoDB, and OpenAI.

## Features

- Resume upload via drag & drop or browse
- PDF and DOCX parsing using `pdf-parse` and `mammoth`
- Text extraction, skill detection, education and experience summary
- AI interview chat with 20 predefined questions per language
- Signup / login with JWT authentication
- Interview session persistence in MongoDB
- Responsive frontend with modern UI, animations, and dark mode

## Setup

1. Copy `.env.example` to `.env`
2. Install dependencies:
   ```bash
   npm install
   ```
3. Start server:
   ```bash
   npm run dev
   ```
4. Open `http://localhost:4000`

## Environment Variables

- `PORT`
- `MONGODB_URI`
- `JWT_SECRET`
- `OPENAI_API_KEY`
