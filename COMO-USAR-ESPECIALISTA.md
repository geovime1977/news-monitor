# news-monitor: guia técnico

## Rodar

    ./start.sh                     # cria .env na primeira vez; sobe a API na 8002

## Arquitetura

FastAPI em `main.py`: `GET /api/news/fetch` (coleta), `GET /api/news`, `POST /api/news/{id}/analyze`, `GET /api/analyses`, `GET /api/analyses/{id}`. `news_fetcher.py` (feedparser), `analyzer.py` (LLM), `database.py` (SQLite via SQLAlchemy), frontend em `static/`.

## Pendências

O README diz Flask e "configure as chaves"; o código é FastAPI e o `start.sh` pede GEMINI_API_KEY, enquanto `requirements.txt` traz `openai`. Conferir qual provedor está ativo antes de usar.
