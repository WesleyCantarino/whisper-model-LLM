# ─────────────────────────────────────────────────────────────────
# Whisper Transcription API — Dockerfile
#
# Versão CPU (padrão). Para GPU, veja os comentários abaixo.
# ─────────────────────────────────────────────────────────────────

# ── BASE IMAGE ────────────────────────────────────────────────────
# CPU (padrão):
FROM python:3.10-slim

# GPU (descomente e comente a linha acima caso tenha NVIDIA + drivers):
# FROM nvidia/cuda:12.1.0-cudnn8-runtime-ubuntu22.04

# ── VARIÁVEIS DE AMBIENTE ─────────────────────────────────────────
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    # Modelo a carregar: tiny | base | small | medium | large-v2 | large-v3
    WHISPER_MODEL=large-v2 \
    # Porta da API
    PORT=8000

# ── DEPENDÊNCIAS DO SISTEMA ───────────────────────────────────────
# ffmpeg é obrigatório para o Whisper processar áudio
RUN apt-get update && apt-get install -y \
    ffmpeg \
    git \
    curl \
    && rm -rf /var/lib/apt/lists/*

# ── WORKDIR ───────────────────────────────────────────────────────
WORKDIR /app

# ── DEPENDÊNCIAS PYTHON ───────────────────────────────────────────
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# ── PRÉ-DOWNLOAD DO MODELO ────────────────────────────────────────
# Baixa o modelo durante o build para que o container já esteja
# pronto para uso sem depender de internet em tempo de execução.
#RUN python -c "import whisper; whisper.load_model('large-v2')"

# ── CÓDIGO DA APLICAÇÃO ───────────────────────────────────────────
COPY app.py .

# ── PORTA EXPOSTA ─────────────────────────────────────────────────
EXPOSE 8000

# ── HEALTHCHECK ───────────────────────────────────────────────────
HEALTHCHECK --interval=30s --timeout=10s --start-period=60s --retries=3 \
    CMD curl -f http://localhost:8000/health || exit 1

# ── ENTRYPOINT ────────────────────────────────────────────────────
CMD ["python", "app.py"]
