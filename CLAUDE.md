# Diretiva de Contexto Global

Sempre consulte as configurações, comandos e subagentes definidos em `~/.claude/` antes de executar tarefas complexas.

---

# CLAUDE.md — news-monitor

## Sobre este projeto

- **O que faz:** <!-- TODO: descrever em 1 linha -->
- **Stack:** Python · FastAPI/Flask
- **Como rodar:** `uvicorn main:app --reload --port 8000`
- **Status:** ativo

## Localização

- **Local:** `~/projetos/news-monitor/`
- **Backup:** `onedrive-eixoestrategico10:repos/news-monitor`
- **Nota no vault:** `01 - Profissional/Projetos/news-monitor.md`

## Comandos principais

```bash
# Instalar
uv venv && uv pip install -r requirements.txt

# Rodar
uvicorn main:app --reload --port 8000

# Backup
rclone copy . onedrive-eixoestrategico10:repos/news-monitor
```

## Governança e riscos

Regras globais: `~/.claude/rules/seguranca.md`.

- **Dono do projeto:** Geovane Virmecati
- **Dados sensíveis:** <!-- TODO: listar se aplicável -->
- **Variáveis de ambiente:** .env (ver .env.example)

## Módulo comum

`eixo_comum/` é cópia de `~/projetos/eixo-comum`. Não editar aqui: alterar lá e rodar `python3 sincronizar.py --gravar`.
