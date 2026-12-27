# News Monitor: guia de uso

Coleta notícias pelas palavras-chave configuradas e analisa cada uma com IA: sentimento, tema e sinais de tendência.

## Como abrir

    cd ~/projetos/news-monitor && ./start.sh

Abra http://localhost:8002. Não precisa de `.env`.

## Uso

Busque as notícias, escolha uma e peça a análise. As análises ficam guardadas para consulta.

## Limites

A análise é da IA: confira a notícia original antes de usar. Fontes e palavras-chave ficam no código de coleta.

## Da notícia à peça

Escolha a IA no alto da tela e clique em "Analisar". O botão "Criar peça" abre a notícia no Estúdio do motor-apresentacao (porta 8500), que precisa estar ligado.

## Escolha da IA

Na tela você escolhe entre Claude Code (assinatura), Gemini, Groq, OpenRouter e Cloudflare (planos gratuitos com limite), OpenAI (paga, nunca escolhida sozinha) e IA local (Ollama, sem internet). As chaves ficam só neste computador, em `~/.config/eixo/ia.env`, e valem para todos os apps.

IA sem pesquisa na web erra referência, lei e número com aparência de certeza. O app avisa: confira cada um.
