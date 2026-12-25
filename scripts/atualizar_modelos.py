"""Gera radar/modelos.md com os modelos publicados nos últimos 45 dias."""
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

CONTAS = ["deepseek-ai", "Qwen", "zai-org", "moonshotai", "MiniMaxAI",
          "tencent", "google", "meta-llama", "openai", "mistralai"]
API = "https://huggingface.co/api/models?author={}&sort=createdAt&direction=-1&limit=100"


def main():
    agora = datetime.now(timezone.utc)
    corte = (agora - timedelta(days=45)).strftime("%Y-%m-%d")
    linhas, falhas = [], []
    for conta in CONTAS:
        try:
            with urllib.request.urlopen(API.format(conta), timeout=30) as r:
                modelos = json.load(r)
        except Exception as erro:
            falhas.append(f"{conta}: {erro}")
            continue
        novos = [m for m in modelos if m["createdAt"][:10] >= corte
                 and not m["id"].endswith(("-FP8", "-BF16", "-GGUF"))]  # ignora variantes
        novos.sort(key=lambda m: m.get("likes", 0), reverse=True)
        for m in novos[:3]:  # os 3 mais curtidos de cada conta
            linhas.append((m["createdAt"][:10], conta, m["id"], m.get("likes", 0)))
    if falhas:  # não sobrescreve a lista com dados pela metade
        sys.exit("Falha ao consultar:\n" + "\n".join(falhas))
    linhas.sort(reverse=True)
    saida = ["# Modelos abertos recentes", "",
             f"Gerado automaticamente em {agora:%d/%m/%Y}. Até 3 por organização, últimos 45 dias.", "",
             "| Publicado | Organização | Modelo | Curtidas |", "|---|---|---|---|"]
    for data, conta, nome, likes in linhas:
        d = datetime.strptime(data, "%Y-%m-%d")
        saida.append(f"| {d:%d/%m} | {conta} | [{nome.split('/')[1]}](https://huggingface.co/{nome}) | {likes} |")
    destino = Path(__file__).resolve().parent.parent / "radar" / "modelos.md"
    destino.write_text("\n".join(saida) + "\n", encoding="utf-8")
    print(f"{len(linhas)} modelos em {destino}")


if __name__ == "__main__":
    main()
