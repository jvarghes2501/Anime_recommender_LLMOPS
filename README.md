# Anime Recommender App

A retrieval-augmented anime recommendation application that uses semantic search over anime synopsis data and generates personalized recommendations with an LLM.

## Tech Stack

- Language: Python 3.10-3.13 (recommended: Python 3.12)
- UI: Streamlit
- LLM Orchestration: LangChain
- LLM Provider: Groq (`llama-3.1-8b-instant`)
- Embeddings: Hugging Face Sentence Transformers (`all-MiniLM-L6-v2`)
- Vector Database: ChromaDB (local persistent store in `chroma_db/`)
- Data Processing: Pandas
- Environment Management: `python-dotenv`, PowerShell bootstrap scripts
- Packaging: `setup.py` editable install
- Containerization: Docker (`python:3.10-slim`)
- Orchestration: Kubernetes (`llmops-k8s.yaml`)

## Project Structure

- `app/app.py`: Streamlit UI entry point
- `pipeline/build_pipeline.py`: Data processing + vector index build
- `pipeline/pipeline.py`: Runtime recommendation pipeline
- `src/data_loader.py`: CSV cleaning and `combined_info` generation
- `src/vector_store.py`: Chroma index creation/loading
- `src/recommender.py`: LangChain RetrievalQA + Groq model
- `config/config.py`: Environment-based settings
- `data/`: Source CSV files
- `chroma_db/`: Persisted vector store

## How It Works

1. Data is loaded from `data/anime_with_synopsis.csv`.
2. Required fields (`Name`, `Genre`, `Synopsis`) are normalized and combined.
3. Combined text is embedded with `all-MiniLM-L6-v2` and stored in Chroma.
4. At runtime, a query retrieves relevant chunks from Chroma.
5. Groq LLM generates exactly 3 recommendations via a custom prompt template.

## Setup (Windows PowerShell)

### 1. Create environment and install dependencies

Option A (recommended, fully automated):

```powershell
.\install-python312.ps1
```

Option B (manual):

```powershell
py -3.12 -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 2. Add environment variables

Create a `.env` file in project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Model is currently configured in `config/config.py` as:

```python
MODEL_NAME = "llama-3.1-8b-instant"
```

### 3. Build the vector store

```powershell
python -m pipeline.build_pipeline
```

### 4. Run the Streamlit app

```powershell
streamlit run app/app.py
```

Open: `http://localhost:8501`

## Docker

Build and run:

```powershell
docker build -t anime-recommender .
docker run -p 8501:8501 --env-file .env anime-recommender
```

## Kubernetes

A deployment and service template is available in `llmops-k8s.yaml`.

Example:

```powershell
kubectl apply -f llmops-k8s.yaml
```

Note: The manifest references secret `llmops-secrets` and image `llmops-app:latest`. Update these for your cluster/image registry.

## Notes

- Python 3.14+ is not supported by this project.
- If data files change, rerun `python -m pipeline.build_pipeline` to rebuild embeddings/index.
- Chroma persistence directory defaults to `chroma_db/`.
