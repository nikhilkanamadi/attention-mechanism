# Attention Visualizer

A minimal prototype for the Attention Visualizer application described in `attention.md`.

## Project structure

- `backend/` - FastAPI backend with attention computation modules
- `frontend/` - Streamlit UI to submit requests and display attention outputs
- `requirements.txt` - Python dependencies

## Setup

1. Create and activate a Python environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Run the backend

```bash
uvicorn backend.main:app --reload --host 0.0.0.0 --port 8000
```

## Run the frontend

```bash
streamlit run frontend/app.py
```

## UI

The frontend uses a polished Streamlit dashboard with uiverse-inspired cards, gradients, and matrix display styling.

## Usage

- Open the Streamlit app in your browser
- Select an attention mechanism
- Enter input values
- Click **Analyze** to view attention weights or matrices

## Notes

- The backend supports an external API at `/analyze` for programmatic callouts
- The implementation is a prototype and uses simple deterministic attention scoring
