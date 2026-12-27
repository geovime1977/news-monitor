#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"

# Cria e ativa venv
if [ ! -d venv ]; then
  echo "→ Criando ambiente virtual Python..."
  python3 -m venv venv
fi
source venv/bin/activate

# Instala dependências
echo "→ Instalando dependências..."
pip install -q -r requirements.txt

echo ""
echo "  ┌──────────────────────────────────────────┐"
echo "  │  Monitor Geopolítico                      │"
echo "  │  Acesse: http://localhost:8002            │"
echo "  └──────────────────────────────────────────┘"
echo ""

uvicorn main:app --host 127.0.0.1 --port 8002 --reload
