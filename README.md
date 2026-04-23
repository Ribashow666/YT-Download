# YTDown 🎬

Baixador de vídeos e áudios do YouTube com interface web, barra de progresso em tempo real e suporte a múltiplas qualidades.

---

## Requisitos

- Python 3.8+
- ffmpeg (recomendado)

---

## Instalação

### 1. Instale as dependências Python

```bash
pip install flask yt-dlp
```

### 2. Instale o ffmpeg

**Windows:**
```cmd
winget install ffmpeg
```

**macOS:**
```bash
brew install ffmpeg
```

**Ubuntu/Debian:**
```bash
sudo apt install ffmpeg
```

> Sem o ffmpeg o app ainda funciona, mas o áudio será baixado no formato original (m4a/webm) em vez de MP3, e o vídeo ficará limitado a formatos que já contêm áudio e vídeo juntos (até 720p geralmente).

---

## Como usar

### 1. Inicie o servidor

```bash
python ytdownloader.py
```

### 2. Abra no navegador

```
http://localhost:5555
```

### 3. Baixe

1. Cole o link do YouTube no campo
2. Clique em **Buscar** para ver o título e thumbnail
3. Escolha **Vídeo (MP4)** ou **Áudio (MP3)**
4. Selecione a qualidade desejada
5. Clique em **Baixar** e aguarde

---

## Funcionalidades

- Prévia com thumbnail, título e duração antes de baixar
- Seleção de qualidade (1080p, 720p, 480p...)
- Download de vídeo em MP4
- Download de áudio em MP3 (requer ffmpeg) ou formato original
- Barra de progresso em tempo real
- Fallback automático quando ffmpeg não está instalado

---

## Onde ficam os arquivos baixados?

Os arquivos ficam temporariamente em `ytdl/downloads/` na mesma pasta do script. Após clicar em baixar no navegador, o arquivo é salvo na pasta de downloads padrão do seu sistema.

---

## Observações

- Use apenas para baixar conteúdos que você tem direito de baixar
- O app roda localmente — nenhum dado é enviado para servidores externos