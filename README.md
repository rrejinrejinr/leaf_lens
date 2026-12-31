\# LeafLens — AI Agriculture Disease Detection \& Knowledge Assistant



LeafLens is a full-stack web app that diagnoses plant leaf diseases from a photo and answers follow-up questions using a retrieval-augmented knowledge assistant.



\*\*Live demo:\*\* https://leaf-lens-brown.vercel.app



> This is an experimental, educational tool. Predictions are not a substitute for advice from an agricultural expert.



\## Features



\- \*\*Disease diagnosis\*\* — upload a leaf photo and get the top-3 most likely crop/disease matches with confidence scores, powered by a fine-tuned MobileNetV2 classifier (38 classes across 14 crops).

\- \*\*Image quality checks\*\* — flags blurry or low-confidence uploads instead of guessing.

\- \*\*Knowledge assistant\*\* — ask natural-language questions about a diagnosis (symptoms, prevention, treatment) and get answers grounded in a curated knowledge base, via a RAG (retrieval-augmented generation) pipeline.

\- \*\*Knowledge base management\*\* — view and add reference documents (PDFs) that back the assistant's answers.



\## Architecture



\*\*Frontend:\*\* React + Vite, deployed on Vercel.



\*\*Backend:\*\* FastAPI, deployed on Render.

\- `POST /api/v1/predict` — image upload → disease prediction

\- `POST /api/v1/chat/ask` — RAG-backed Q\&A

\- `GET/POST/DELETE /api/v1/knowledge/documents` — knowledge base management



\*\*Disease classifier:\*\* MobileNetV2, fine-tuned on a plant-disease image dataset, exported to \*\*ONNX\*\* and served with `onnxruntime` (rather than full `torch`/`torchvision`) to keep the deployed service's memory footprint small enough for free-tier hosting.



\*\*RAG pipeline:\*\*

\- Documents are chunked and embedded with `fastembed` (ONNX-based, no `torch` dependency)

\- Vectors are indexed with FAISS for similarity search

\- Answers are generated with Groq's LLM API, grounded in retrieved chunks



\*\*Storage:\*\* SQLite + a local FAISS index. The knowledge base auto-seeds itself from 38 built-in fact sheets on startup if empty — this keeps the backend stateless-friendly on hosts with ephemeral disks (the knowledge base, not user data, is what's rebuilt).



\## Tech stack



| Layer | Technology |

|---|---|

| Frontend | React, Vite |

| Backend | FastAPI, SQLAlchemy, Pydantic |

| ML inference | ONNX Runtime (MobileNetV2) |

| Embeddings | fastembed (BAAI/bge-small-en-v1.5) |

| Vector search | FAISS |

| LLM | Groq API |

| PDF processing | PyMuPDF |

| Deployment | Render (backend), Vercel (frontend) |



\## Running locally



\### Backend



```bash

cd backend

python -m venv venv

venv\\Scripts\\activate        # Windows

pip install -r requirements.txt

copy .env.example .env       # fill in GROQ\_API\_KEY

uvicorn app.main:app --reload

```



The backend auto-seeds its knowledge base on first run. API docs are available at `http://127.0.0.1:8000/docs`.



\### Frontend



```bash

cd frontend

npm install

copy .env.example .env       # set VITE\_API\_URL to your backend URL

npm run dev

```



\### Training/exporting the classifier



Model training lives in `ml/` (not required to run the app — pretrained weights are included).



```bash

cd ml

python train.py            # trains and saves mobilenetv2\_plant\_disease.pth

python export\_onnx.py      # converts to .onnx for serving

```



\## Deployment notes



\- The backend is deployed on Render's free tier, which required two deliberate choices to fit the memory limit: using `fastembed` instead of `sentence-transformers`, and ONNX Runtime instead of `torch`/`torchvision` for the classifier — removing the biggest memory costs without changing model behavior.

\- `PYTHON\_VERSION` is pinned via a Render environment variable (not `runtime.txt`, which isn't read for this service type).

\- `CORS\_ORIGINS` on the backend is scoped to the deployed frontend's exact domain.



\## Project structure



```

agri-assistant/

├── backend/          # FastAPI app

│   ├── app/

│   │   ├── api/          # route handlers

│   │   ├── services/     # classifier, embedder, RAG, ingestion

│   │   └── models.py

│   └── requirements.txt

├── frontend/          # React + Vite app

├── ml/                 # training, evaluation, ONNX export

│   └── artifacts/       # trained weights, class names

```



\## Disclaimer



This tool is a student/portfolio project for demonstrating a full ML + RAG pipeline end-to-end. It is not a validated diagnostic tool and should not be used for real agricultural decisions without expert consultation.

