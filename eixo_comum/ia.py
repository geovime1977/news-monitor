"""IAs dos apps Eixo num só lugar: Claude Code, planos gratuitos (Gemini, Groq, Cloudflare, OpenRouter), OpenAI e IA local.

Chaves: variável de ambiente, .env do app ou o cofre comum ~/.config/eixo/ia.env. Uma falha nunca troca para motor pago sozinha.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import socket
import subprocess
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from types import SimpleNamespace

APP = Path(__file__).resolve().parent.parent
COFRE = Path.home() / ".config" / "eixo" / "ia.env"
OLLAMA = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
MOTORES = {
    "Claude Code": {"nota": "sua assinatura; recomendado", "web": True},
    "Gemini": {"chave": "GEMINI_API_KEY", "url": "https://generativelanguage.googleapis.com/v1beta/openai", "modelo": "gemini-flash-latest",
               "reservas": ["gemini-flash-lite-latest"], "espera": 60, "nota": "gratuito; aceita texto longo; o Google pode usar o que você envia"},
    "Groq": {"chave": "GROQ_API_KEY", "url": "https://api.groq.com/openai/v1", "modelo": "openai/gpt-oss-120b", "nota": "gratuito e rápido; recusa texto longo"},
    "OpenRouter": {"chave": "OPENROUTER_API_KEY", "url": "https://openrouter.ai/api/v1", "modelo": "openrouter/free", "nota": "gratuito; escolhe entre vários modelos abertos"},
    "Cloudflare": {"chave": "CLOUDFLARE_API_KEY", "url_env": "CLOUDFLARE_BASE_URL", "modelo": "@cf/meta/llama-3.3-70b-instruct-fp8-fast", "nota": "gratuito com cota diária; texto médio"},
    "OpenAI": {"chave": "OPENAI_API_KEY", "url": "https://api.openai.com/v1", "modelo": "gpt-5.4-mini", "nota": "cobra por uso", "web": True},
    "IA local": {"nota": "sem internet; só rascunho, confira tudo"},
}
NOMES_CHAVES = ("GEMINI_API_KEY", "GROQ_API_KEY", "OPENROUTER_API_KEY", "CLOUDFLARE_API_KEY", "CLOUDFLARE_BASE_URL", "OPENAI_API_KEY")
_atual = ""


def _env(p: Path) -> dict[str, str]:
    if not p.exists():
        return {}
    return {m[1]: m[2].strip().strip("\"'") for m in re.finditer(r"^(?:export )?([A-Z][A-Z0-9_]*)=(.*)$", p.read_text(encoding="utf-8", errors="ignore"), re.M)}


def chave(nome: str) -> str:
    return os.environ.get(nome) or _env(APP / ".env").get(nome) or _env(COFRE).get(nome) or ""


def salvar_chave(nome: str, valor: str) -> None:
    valor = valor.strip()
    if nome not in NOMES_CHAVES or not re.fullmatch(r"[\x21-\x7e]{8,500}", valor):
        raise ValueError("Chave inválida: cole sem espaços nem quebras de linha.")
    COFRE.parent.mkdir(parents=True, exist_ok=True)
    tudo = _env(COFRE) | {nome: valor}
    fd, tmp = tempfile.mkstemp(dir=COFRE.parent)
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.writelines(f"{k}={v}\n" for k, v in tudo.items())
    os.replace(tmp, COFRE)


def _claude() -> str | None:
    return shutil.which("claude") or next((c for c in ("/opt/homebrew/bin/claude", str(Path.home() / ".local/bin/claude")) if os.path.exists(c)), None)


def disponiveis() -> list[str]:
    out = []
    for n, m in MOTORES.items():
        if n == "Claude Code":
            ok = bool(_claude())
        elif n == "IA local":
            ok = bool(shutil.which("ollama") or os.path.exists("/opt/homebrew/bin/ollama"))
        else:
            ok = bool(chave(m["chave"]) and (m.get("url") or chave(m["url_env"])))
        if ok:
            out.append(n)
    return out


def escolher(nome: str) -> None:
    global _atual
    if nome not in MOTORES:
        raise ValueError(f"IA desconhecida: {nome}")
    _atual = nome


def atual() -> str:
    """Sem escolha: a primeira disponível que não cobra por uso."""
    return _atual or next((n for n in disponiveis() if n != "OpenAI"), "IA local")


def tem_web(nome: str = "") -> bool:
    return bool(MOTORES[nome or atual()].get("web"))


def tem_internet() -> bool:
    try:
        socket.create_connection(("1.1.1.1", 443), timeout=2).close()
        return True
    except OSError:
        return False


def _post(url: str, corpo: dict, cab: dict, limite: int) -> dict:
    req = urllib.request.Request(url, json.dumps(corpo).encode(), {"Content-Type": "application/json", "User-Agent": "eixo-comum/1", **cab})
    with urllib.request.urlopen(req, timeout=limite) as r:
        return json.loads(r.read())


def _via_claude(prompt: str, sistema: str, web: bool, limite: int) -> str:
    exe = _claude()
    if not exe:
        raise RuntimeError("O Claude Code não está instalado neste computador.")
    # sem MCP, configurações nem ferramentas (só busca quando pedida): texto de terceiros não aciona nada no computador
    cmd = [exe, "-p", "--tools", "WebSearch" if web else "", "--strict-mcp-config", "--setting-sources", "", "--no-session-persistence",
           "--disable-slash-commands", "--system-prompt", sistema or "Responda em português do Brasil.", "--output-format", "json"]
    if web:
        cmd += ["--allowedTools", "WebSearch"]
    env = {k: v for k, v in os.environ.items() if not k.startswith("CLAUDECODE")}
    try:
        s = subprocess.run(cmd, input=prompt, capture_output=True, text=True, timeout=limite, cwd=tempfile.gettempdir(), env=env, check=False)
        d = json.loads(s.stdout)
    except subprocess.TimeoutExpired:
        raise RuntimeError("O Claude Code demorou demais.") from None
    except json.JSONDecodeError:
        raise RuntimeError(s.stderr.strip()[-300:] or "O Claude Code não respondeu.") from None
    if s.returncode or d.get("is_error"):
        raise RuntimeError(f"Claude Code: {str(d.get('result') or 'erro')[:300]}")
    return d["result"]


def _via_local(prompt: str, sistema: str, em_json: bool, limite: int) -> str:
    try:
        with urllib.request.urlopen(f"{OLLAMA}/api/tags", timeout=5) as r:
            nomes = [m["name"] for m in json.loads(r.read())["models"] if "embed" not in m["name"]]
    except OSError:
        raise RuntimeError("A IA local está desligada. No terminal: offline liga") from None
    if not nomes:
        raise RuntimeError("Nenhum modelo local instalado.")
    m = next((n for p in ("eixo-geral", "qwen2.5") for n in nomes if n.startswith(p)), nomes[0])
    if len(prompt) > 18_000:
        raise RuntimeError(f"Texto longo demais para a IA local ({len(prompt)} caracteres; o limite é 18 mil).")
    corpo = {"model": m, "stream": False, "messages": [{"role": "system", "content": sistema}, {"role": "user", "content": prompt}], "options": {"num_ctx": 8192, "temperature": 0.1}}
    if em_json:
        corpo["format"] = "json"
    try:
        return _post(f"{OLLAMA}/api/chat", corpo, {}, limite)["message"]["content"]
    except OSError as e:
        raise RuntimeError(f"A IA local não respondeu ({type(e).__name__}).") from None


def _via_api(nome: str, prompt: str, sistema: str, em_json: bool, web: bool, limite: int) -> str:
    m = MOTORES[nome]
    k, url = chave(m["chave"]), (m.get("url") or chave(m.get("url_env", ""))).rstrip("/")
    if not k or not url:
        raise RuntimeError(f"{nome} está sem chave. Cole em 'Chaves das IAs'.")
    cab = {"Authorization": f"Bearer {k}"}
    msgs = [{"role": "system", "content": sistema or "Responda em português do Brasil."}, {"role": "user", "content": prompt}]
    prefixo = nome.upper()
    modelos = [chave(f"{prefixo}_MODELO") or m["modelo"], *m.get("reservas", [])]
    for i, modelo in enumerate(modelos):
        ultimo = i == len(modelos) - 1
        tempo = limite if ultimo else min(limite, m.get("espera", limite))
        try:
            if nome == "OpenAI" and web:
                d = _post(f"{url}/responses", {"model": modelo, "input": msgs, "tools": [{"type": "web_search"}]}, cab, tempo)
                return "".join(c.get("text", "") for o in d["output"] if o["type"] == "message" for c in o["content"])
            corpo = {"model": modelo, "messages": msgs}
            if em_json and nome in ("OpenAI", "Gemini", "Groq"):
                corpo["response_format"] = {"type": "json_object"}
            if nome == "Cloudflare":
                corpo["max_tokens"] = 4000
            e = _post(f"{url}/chat/completions", corpo, cab, tempo)["choices"][0]
            if e.get("finish_reason") == "length":
                raise RuntimeError(f"{nome} cortou a resposta no meio. Use outra IA.")
            if not e["message"].get("content"):
                raise RuntimeError(f"{nome} devolveu resposta vazia.")
            return e["message"]["content"]
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and not ultimo:
                time.sleep(1)
                continue
            motivo = {401: "chave recusada", 403: "chave sem permissão", 413: "texto longo demais para o plano gratuito", 429: "limite do plano atingido; espere ou use outra IA",
                      503: "serviço sobrecarregado"}.get(e.code) or e.read()[:200].decode(errors="ignore").replace(k, "***")
            raise RuntimeError(f"{nome} recusou ({e.code}): {motivo}") from None
        except (OSError, KeyError, IndexError) as e:
            if not ultimo:
                continue
            raise RuntimeError(f"{nome} não respondeu ({type(e).__name__}).") from None
    raise RuntimeError(f"{nome} não respondeu.")


def gerar(prompt: str, sistema: str = "", motor: str = "", em_json: bool = False, web: bool = False, limite: int = 600) -> str:
    nome = motor or atual()
    web = web and tem_web(nome)
    if nome == "Claude Code":
        return _via_claude(prompt + ("\n\nResponda somente com o JSON pedido." if em_json else ""), sistema, web, limite)
    if nome == "IA local":
        return _via_local(prompt, sistema, em_json, limite)
    return _via_api(nome, prompt, sistema, em_json, web, limite)


def sem_cerca(t: str) -> str:
    """Tira ``` e conversa em volta de um JSON."""
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t.strip())
    try:
        json.loads(t)
    except ValueError:
        a, b = t.find("{"), t.rfind("}")
        if 0 <= a < b:
            t = t[a:b + 1]
    return t


class ClienteCompativel:
    """Mesmo formato do cliente da OpenAI, para apps antigos usarem qualquer IA sem reescrever as chamadas."""

    def __init__(self):
        self.chat = SimpleNamespace(completions=SimpleNamespace(create=self._chat))
        self.responses = SimpleNamespace(create=self._resposta)

    @staticmethod
    def _partes(msgs) -> tuple[str, str]:
        msgs = [{"role": "user", "content": msgs}] if isinstance(msgs, str) else msgs
        return ("\n\n".join(m["content"] for m in msgs if m["role"] != "system"), "\n\n".join(m["content"] for m in msgs if m["role"] == "system"))

    def _chat(self, messages, response_format=None, **_):
        em_json = (response_format or {}).get("type", "").startswith("json")
        t = gerar(*self._partes(messages), em_json=em_json)
        return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=sem_cerca(t) if em_json else t), finish_reason="stop")])

    def _resposta(self, input, tools=None, **_):
        return SimpleNamespace(output_text=gerar(*self._partes(input), web=bool(tools)))
