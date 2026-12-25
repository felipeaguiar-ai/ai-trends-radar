"""Gera radar/modelos.md com os modelos publicados nos últimos 45 dias."""
import json
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

CONTAS = ["deepseek-ai", "Qwen", "zai-org", "moonshotai", "MiniMaxAI",
          "tencent", "google", "meta-llama", "openai", "mistralai"]
API = "https://huggingface.co/api/models?author={}&sort=createdAt&direction=-1&limit=100"

# Frases específicas, pelo começo do nome do modelo. Edite à vontade.
DESCRICOES = {
    "Qwen4-": "Conversa, escreve, programa e entende imagens",
    "DeepSeek-V4.1": "Conversa e programa; bom em tarefas longas, com ferramentas",
    "GLM-5.4": "Programa e resolve tarefas complexas",
    "Hy4": "Assistente que entende texto e imagens",
    "Hy-MT": "Traduz textos entre idiomas",
    "NemoChonk": "Modelo de conversa e imagens, ainda em versão de teste",
    "Mistral-Multimodal-Embed": "Ajuda a buscar textos e imagens parecidos",
    "medgemma": "Especializado em medicina; não substitui um médico",
    "magenta-realtime": "Cria música em tempo real",
}
# Para modelos novos, sem frase própria: descrição pelo tipo informado no site.
TIPOS = {
    "text-generation": "Conversa, escreve e responde perguntas",
    "image-text-to-text": "Entende imagens e texto e responde por escrito",
    "any-to-any": "Trabalha com texto, imagem e áudio",
    "translation": "Traduz textos",
    "text-to-image": "Cria imagens a partir de texto",
    "text-to-video": "Cria vídeos a partir de texto",
    "image-to-video": "Transforma imagem em vídeo",
    "text-to-speech": "Transforma texto em voz",
    "automatic-speech-recognition": "Transforma voz em texto",
    "audio-to-audio": "Gera ou transforma áudio",
    "feature-extraction": "Ajuda a organizar e buscar informações",
}


def descrever(modelo):
    nome = modelo["id"].split("/")[1]
    for prefixo, frase in DESCRICOES.items():
        if nome.startswith(prefixo):
            return frase
    return TIPOS.get(modelo.get("pipeline_tag"), "Veja a página do modelo")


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
            linhas.append((m["createdAt"][:10], conta, m["id"], m.get("likes", 0), descrever(m)))
    if falhas:  # não sobrescreve a lista com dados pela metade
        sys.exit("Falha ao consultar:\n" + "\n".join(falhas))
    linhas.sort(reverse=True)
    saida = ["# Modelos abertos recentes", "",
             f"Gerado automaticamente em {agora:%d/%m/%Y}. Até 3 por organização, últimos 45 dias.", "",
             "| Publicado | Organização | Modelo | Para que serve | Curtidas |", "|---|---|---|---|---|"]
    for data, conta, nome, likes, frase in linhas:
        d = datetime.strptime(data, "%Y-%m-%d")
        saida.append(f"| {d:%d/%m} | {conta} | [{nome.split('/')[1]}](https://huggingface.co/{nome}) | {frase} | {likes} |")
    destino = Path(__file__).resolve().parent.parent / "radar" / "modelos.md"
    destino.write_text("\n".join(saida) + "\n", encoding="utf-8")
    print(f"{len(linhas)} modelos em {destino}")


if __name__ == "__main__":
    main()
