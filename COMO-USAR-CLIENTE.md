# News Monitor: guia de uso

Coleta notícias pelas palavras-chave configuradas e analisa cada uma com IA: sentimento, tema e sinais de tendência.

## Como abrir

    cd ~/projetos/news-monitor && ./start.sh

Abra http://localhost:8002. Na primeira vez o script cria o `.env`: coloque a chave da IA (GEMINI_API_KEY) e rode de novo.

## Uso

Busque as notícias, escolha uma e peça a análise. As análises ficam guardadas para consulta.

## Limites

A análise é da IA: confira a notícia original antes de usar. Fontes e palavras-chave ficam no código de coleta.
