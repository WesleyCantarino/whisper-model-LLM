# 🎙️ Whisper Transcription API

API local para transcrição de áudio usando [OpenAI Whisper](https://github.com/openai/whisper), empacotada em Docker com FastAPI.

---

## 🚀 Subindo o container

```bash
# Build + start
docker compose up --build

# Em background
docker compose up --build -d
```

> ⚠️ O primeiro build pode demorar alguns minutos — ele baixa o modelo `large-v2` (~3GB) e instala as dependências.

---

## 📡 Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/` | Status da API |
| GET | `/health` | Healthcheck |
| POST | `/transcribe` | Transcrição completa (com segmentos) |
| GET | `/docs` | Swagger UI interativo |

---

## 🔧 Uso com curl

### Transcrição simples (português)
```bash
curl -X POST http://localhost:8000/transcribe \
  -F "file=@seu_audio.wav"
```

### Forçar idioma
```bash
curl -X POST "http://localhost:8000/transcribe?language=en" \
  -F "file=@audio.mp3"
```

### Sem timestamps (só o texto)
```bash
curl -X POST "http://localhost:8000/transcribe?without_timestamps=true" \
  -F "file=@audio.wav"
```

### Traduzir para inglês
```bash
curl -X POST "http://localhost:8000/transcribe?task=translate" \
  -F "file=@audio_portugues.wav"
```

---

## 📦 Exemplo de resposta

```json
{
  "text": "Olá, aqui é a transcrição completa do áudio.",
  "language": "pt",
  "model": "large-v2",
  "device": "cpu",
  "segments": [
    { "id": 0, "start": 0.0,  "end": 2.5,  "text": "Olá, aqui é" },
    { "id": 1, "start": 2.5,  "end": 5.1,  "text": "a transcrição completa do áudio." }
  ]
}
```

---

## ⚙️ Configuração

Edite o `docker-compose.yml` para mudar variáveis de ambiente:

| Variável | Padrão | Opções |
|----------|--------|--------|
| `WHISPER_MODEL` | `large-v2` | `tiny`, `base`, `small`, `medium`, `large-v2`, `large-v3` |
| `PORT` | `8000` | Qualquer porta livre |

### Modelos disponíveis (CPU)

| Modelo | RAM necessária | Velocidade | Precisão |
|--------|---------------|------------|----------|
| `tiny` | ~1 GB | ⚡⚡⚡⚡⚡ | ★★☆☆☆ |
| `base` | ~1 GB | ⚡⚡⚡⚡ | ★★★☆☆ |
| `small` | ~2 GB | ⚡⚡⚡ | ★★★★☆ |
| `medium` | ~5 GB | ⚡⚡ | ★★★★☆ |
| `large-v2` | ~10 GB | ⚡ | ★★★★★ |

---

## 🖥️ GPU (NVIDIA)

1. No `Dockerfile`, troque a base image:
```dockerfile
# Comente:
FROM python:3.10-slim
# Descomente:
FROM nvidia/cuda:12.1.0-cudnn8-runtime-ubuntu22.04
```

2. No `requirements.txt`, troque o torch CPU pelo GPU:
```
# Comente as linhas de CPU e descomente:
torch==2.3.0
torchaudio==2.3.0
```

3. No `docker-compose.yml`, descomente o bloco `deploy`.

---

## 🗂️ Formatos de áudio suportados

`.wav` · `.mp3` · `.m4a` · `.ogg` · `.flac` · `.webm` · `.mp4` · `.mpeg`

---

## 📁 Estrutura do projeto

```
whisper-api/
├── app.py              # API FastAPI
├── requirements.txt    # Dependências Python
├── Dockerfile          # Build da imagem
├── docker-compose.yml  # Orquestração
└── README.md
```
