# News Monitor

Sistema de monitoramento e análise automática de notícias com PLN (Processamento de Linguagem Natural).

## Funcionalidades

- Coleta automática de notícias por palavras-chave
- Análise de sentimento e classificação temática via LLM
- Detecção de sinais fracos e tendências emergentes
- Dashboard web com histórico e alertas
- Banco de dados local SQLite

## Stack

- Python 3, Flask, SQLite, NLP/LLM

## Como executar

```bash
git clone https://github.com/geovime1977/news-monitor.git
cd news-monitor
pip install -r requirements.txt
cp .env.example .env  # configure as chaves de API
python main.py
```

## Estrutura

```
news-monitor/
├── main.py          # Ponto de entrada
├── news_fetcher.py  # Coleta de notícias
├── analyzer.py      # Análise NLP
├── database.py      # Persistência SQLite
└── static/          # Frontend
```

*Desenvolvido por Geovane Virmecati*

## Exemplos de Uso

### Instalação
```bash
uv venv && uv pip install -r requirements.txt
```

### Executar
```bash
uvicorn main:app --reload --port 8000
# docs: http://localhost:8000/docs
```

### Benchmark
<!-- TODO: adicionar métricas de desempenho -->

### Caso Real
<!-- TODO: adicionar caso real de aplicação -->

## Da notícia à peça

Escolha a IA no alto da tela e clique em "Analisar". O botão "Criar peça" abre a notícia no Estúdio do motor-apresentacao (porta 8500), que precisa estar ligado.

## Escolha da IA

Na tela você escolhe entre Claude Code (assinatura), Gemini, Groq, OpenRouter e Cloudflare (planos gratuitos com limite), OpenAI (paga, nunca escolhida sozinha) e IA local (Ollama, sem internet). As chaves ficam só neste computador, em `~/.config/eixo/ia.env`, e valem para todos os apps.

IA sem pesquisa na web erra referência, lei e número com aparência de certeza. O app avisa: confira cada um.
