# AI Utility REST API

A production-ready FastAPI REST API for an AI/ML internship assignment. The API provides three practical AI utilities: text summarization, text translation, and professional email generation. It supports OpenAI or Google Gemini through environment variables and includes a local mock provider for development and tests.

## Features

- FastAPI application with automatic `/docs` and `/redoc` documentation
- Pydantic request validation with meaningful error messages
- Configurable LLM provider: `openai`, `gemini`, or `mock`
- Modular architecture with routes, models, services, config, logging, and exceptions
- Global exception handling with consistent JSON responses
- CORS middleware enabled
- Python logging configuration
- Environment variable support through `.env`
- Unit tests with pytest
- Type hints and docstrings throughout the source code

## Installation

```bash
git clone <your-repository-url>
cd ai-api-assignment
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On macOS or Linux, activate the virtual environment with:

```bash
source .venv/bin/activate
```

## Environment Setup

Copy the example environment file:

```bash
copy .env.example .env
```

On macOS or Linux:

```bash
cp .env.example .env
```

Use the mock provider for local development without API keys:

```env
LLM_PROVIDER="mock"
```

Use OpenAI:

```env
LLM_PROVIDER="openai"
OPENAI_API_KEY="your-openai-api-key"
OPENAI_MODEL="gpt-4o-mini"
```

Use Google Gemini:

```env
LLM_PROVIDER="gemini"
GEMINI_API_KEY="your-gemini-api-key"
GEMINI_MODEL="gemini-1.5-flash"
```

## Running Locally

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## API Documentation

FastAPI automatically generates interactive documentation:

- Swagger UI: `http://127.0.0.1:8000/docs`
- ReDoc: `http://127.0.0.1:8000/redoc`

## API Endpoints

### Health Check

```bash
curl http://127.0.0.1:8000/health
```

Example response:

```json
{
  "success": true,
  "status": "ok",
  "app": "AI Utility REST API",
  "version": "1.0.0",
  "provider": "mock"
}
```

### Summarize Text

```bash
curl -X POST http://127.0.0.1:8000/summarize ^
  -H "Content-Type: application/json" ^
  -d "{\"text\":\"FastAPI is a modern Python web framework designed for building APIs with automatic validation, documentation, and strong developer ergonomics.\"}"
```

Example request:

```json
{
  "text": "FastAPI is a modern Python web framework designed for building APIs with automatic validation, documentation, and strong developer ergonomics."
}
```

Example response:

```json
{
  "success": true,
  "summary": "FastAPI is a modern Python web framework designed for building APIs with automatic validation, documentation, and strong developer ergonomics."
}
```

### Translate Text

```bash
curl -X POST http://127.0.0.1:8000/translate ^
  -H "Content-Type: application/json" ^
  -d "{\"text\":\"Good morning, welcome to the internship program.\",\"language\":\"French\"}"
```

Example request:

```json
{
  "text": "Good morning, welcome to the internship program.",
  "language": "French"
}
```

Example response:

```json
{
  "success": true,
  "translation": "Bonjour, bienvenue dans le programme de stage."
}
```

### Generate Email

```bash
curl -X POST http://127.0.0.1:8000/generate-email ^
  -H "Content-Type: application/json" ^
  -d "{\"purpose\":\"Internship Application\",\"recipient\":\"HR Manager\",\"tone\":\"Professional\"}"
```

Example request:

```json
{
  "purpose": "Internship Application",
  "recipient": "HR Manager",
  "tone": "Professional"
}
```

Example response:

```json
{
  "success": true,
  "email": "Subject: Internship Application\n\nDear HR Manager,\n\nI am writing to express my interest in the internship opportunity...\n\nSincerely,\nYour Name"
}
```

## Error Response Format

All handled errors use a consistent JSON structure:

```json
{
  "success": false,
  "error": {
    "message": "Request validation failed.",
    "details": []
  }
}
```

## Running Tests

```bash
pytest
```

The tests use the `mock` LLM provider by default, so no external API key is required.

## Folder Structure

```text
ai-api-assignment/
|
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── logger.py
│   ├── models.py
│   ├── routes.py
│   ├── services.py
│   ├── exceptions.py
│   └── utils.py
|
├── tests/
│   ├── test_summarize.py
│   ├── test_translate.py
│   └── test_email.py
|
├── .env.example
├── .gitignore
├── requirements.txt
├── README.md
└── LICENSE
```

## Future Improvements

- Add authentication and rate limiting for public deployments
- Add Docker and docker-compose files
- Add CI workflows for linting, testing, and security checks
- Add request IDs for distributed tracing
- Persist request analytics in a database
- Add streaming responses for long AI generations
- Add provider-specific retry and backoff policies

