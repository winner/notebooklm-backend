# NotebookLM Backend

A FastAPI-based backend service for NotebookLM with LangChain, LangGraph, and ChromaDB integration.

## 🐳 Docker Setup

### Prerequisites

- [Docker](https://docs.docker.com/get-docker/) installed
- [Docker Compose](https://docs.docker.com/compose/install/) installed
- OpenAI API key

### Environment Configuration

1. Create a `.env` file in the project root:

```bash
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional - LangSmith tracing
LANGCHAIN_TRACING_V2=false
LANGCHAIN_API_KEY=your_langsmith_api_key
LANGCHAIN_PROJECT=notebooklm-agent
```

### 🚀 Quick Start (Development)

Build and start all services:

```bash
docker-compose up --build
```

Or run in detached mode:

```bash
docker-compose up -d --build
```

### 📦 Services

The Docker setup includes the following services:

| Service | Port | Description |
|---------|------|-------------|
| **notebooklm-api** | 8000 | FastAPI application |
| **postgres** | 5432 | PostgreSQL database |
| **phoenix** | 6006 | Arize Phoenix observability |

### 🔧 Useful Commands

**Start services:**
```bash
docker-compose up -d
```

**Stop services:**
```bash
docker-compose down
```

**View logs:**
```bash
# All services
docker-compose logs -f

# Specific service
docker-compose logs -f notebooklm-api
```

**Rebuild after code changes:**
```bash
docker-compose up --build
```

**Remove all data (volumes):**
```bash
docker-compose down -v
```

**Check service status:**
```bash
docker-compose ps
```

### 🌐 Production Deployment

For production, use the production compose file:

```bash
docker-compose -f docker-compose.yml -f docker-compose.prod.yml up -d --build
```

### 📍 API Endpoints

Once running, access the services at:

- **API**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health
- **Phoenix UI**: http://localhost:6006

### 🗄️ Data Persistence

Docker volumes are used to persist data:

- `postgres_data` - PostgreSQL database
- `phoenix_data` - Phoenix observability data
- `uploads_data` - Uploaded documents
- `chroma_data` - ChromaDB vector store

### 🐛 Troubleshooting

**Check if services are healthy:**
```bash
docker-compose ps
```

**View API logs:**
```bash
docker-compose logs notebooklm-api
```

**Access container shell:**
```bash
docker-compose exec notebooklm-api /bin/bash
```

**Reset everything:**
```bash
docker-compose down -v
docker-compose up --build
```
