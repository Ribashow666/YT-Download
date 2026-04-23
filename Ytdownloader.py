from flask import Flask, request, jsonify, send_file, render_template_string
import yt_dlp
import os
import threading
import uuid
import json

app = Flask(__name__)
DOWNLOAD_DIR = "/home/claude/ytdl/downloads"
os.makedirs(DOWNLOAD_DIR, exist_ok=True)

jobs = {}

HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>YT Downloader</title>
<link href="https://fonts.googleapis.com/css2?family=Syne:wght@400;700;800&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">
<style>
  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --red: #E24B4A;
    --red-light: #FCEBEB;
    --red-dark: #A32D2D;
    --bg: #0c0c0c;
    --surface: #161616;
    --surface2: #1f1f1f;
    --border: rgba(255,255,255,0.08);
    --text: #f0ece4;
    --muted: #888;
    --accent: #E24B4A;
  }

  body {
    background: var(--bg);
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 3rem 1.5rem 4rem;
  }

  header {
    text-align: center;
    margin-bottom: 3.5rem;
  }

  .logo {
    display: inline-flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 0.75rem;
  }

  .logo-icon {
    width: 38px; height: 38px;
    background: var(--red);
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
  }

  .logo-icon svg { width: 20px; height: 20px; fill: white; }

  h1 {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2rem, 5vw, 3.2rem);
    font-weight: 800;
    letter-spacing: -0.03em;
    line-height: 1;
  }

  h1 span { color: var(--red); }

  .subtitle {
    color: var(--muted);
    font-size: 0.95rem;
    margin-top: 0.5rem;
    font-weight: 300;
  }

  .card {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 20px;
    padding: 2rem;
    width: 100%;
    max-width: 620px;
  }

  .input-row {
    display: flex;
    gap: 10px;
    margin-bottom: 1rem;
  }

  input[type="text"] {
    flex: 1;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 10px;
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
    font-size: 0.9rem;
    padding: 0.75rem 1rem;
    outline: none;
    transition: border-color 0.2s;
  }

  input[type="text"]:focus { border-color: var(--red); }
  input[type="text"]::placeholder { color: var(--muted); }

  .btn-fetch {
    background: var(--red);
    border: none;
    border-radius: 10px;
    color: white;
    cursor: pointer;
    font-family: 'Syne', sans-serif;
    font-size: 0.85rem;
    font-weight: 700;
    letter-spacing: 0.04em;
    padding: 0 1.25rem;
    transition: opacity 0.2s, transform 0.1s;
    white-space: nowrap;
  }

  .btn-fetch:hover { opacity: 0.85; }
  .btn-fetch:active { transform: scale(0.97); }
  .btn-fetch:disabled { opacity: 0.4; cursor: not-allowed; }

  .options-row {
    display: flex;
    gap: 10px;
    margin-bottom: 1.5rem;
    flex-wrap: wrap;
  }

  .radio-btn {
    flex: 1;
    min-width: 120px;
  }

  .radio-btn input { display: none; }

  .radio-btn label {
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 10px;
    cursor: pointer;
    font-size: 0.85rem;
    font-weight: 500;
    padding: 0.65rem;
    transition: all 0.15s;
    user-select: none;
  }

  .radio-btn input:checked + label {
    background: rgba(226,75,74,0.15);
    border-color: var(--red);
    color: #f57473;
  }

  .radio-btn label:hover { border-color: rgba(226,75,74,0.4); }

  #preview {
    display: none;
    margin-bottom: 1.5rem;
    padding: 1rem;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 12px;
    gap: 1rem;
  }

  #preview.show { display: flex; }

  #preview img {
    width: 100px;
    height: 60px;
    object-fit: cover;
    border-radius: 8px;
    flex-shrink: 0;
  }

  .preview-info { overflow: hidden; }

  .preview-title {
    font-size: 0.9rem;
    font-weight: 500;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
    margin-bottom: 4px;
  }

  .preview-meta {
    font-size: 0.78rem;
    color: var(--muted);
  }

  .btn-download {
    width: 100%;
    background: var(--red);
    border: none;
    border-radius: 12px;
    color: white;
    cursor: pointer;
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    letter-spacing: 0.03em;
    padding: 0.9rem;
    transition: opacity 0.2s, transform 0.1s;
  }

  .btn-download:hover { opacity: 0.88; }
  .btn-download:active { transform: scale(0.99); }
  .btn-download:disabled { opacity: 0.4; cursor: not-allowed; }

  #status {
    margin-top: 1.25rem;
    display: none;
  }

  #status.show { display: block; }

  .progress-bar-wrap {
    background: var(--surface2);
    border-radius: 99px;
    height: 6px;
    margin-bottom: 0.6rem;
    overflow: hidden;
  }

  .progress-bar {
    background: var(--red);
    border-radius: 99px;
    height: 100%;
    width: 0%;
    transition: width 0.3s ease;
  }

  .progress-bar.indeterminate {
    width: 40%;
    animation: slide 1.2s infinite ease-in-out;
  }

  @keyframes slide {
    0% { transform: translateX(-100%); }
    100% { transform: translateX(300%); }
  }

  .status-text {
    color: var(--muted);
    font-size: 0.82rem;
    text-align: center;
  }

  .status-text.error { color: #f57473; }
  .status-text.success { color: #5DCAA5; }

  .formats-wrap {
    display: none;
    margin-bottom: 1.5rem;
  }

  .formats-wrap.show { display: block; }

  .formats-label {
    font-size: 0.78rem;
    color: var(--muted);
    margin-bottom: 0.5rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
  }

  select {
    width: 100%;
    background: var(--surface2);
    border: 1px solid var(--border);
    border-radius: 10px;
    color: var(--text);
    font-family: 'DM Sans', sans-serif;
    font-size: 0.88rem;
    padding: 0.65rem 0.9rem;
    outline: none;
    cursor: pointer;
  }

  select:focus { border-color: var(--red); }

  footer {
    margin-top: 2.5rem;
    color: var(--muted);
    font-size: 0.78rem;
    text-align: center;
    opacity: 0.6;
  }
</style>
</head>
<body>

<header>
  <div class="logo">
    <div class="logo-icon">
      <svg viewBox="0 0 24 24"><path d="M10 15l5.19-3L10 9v6m11.56-7.83c.13.47.22 1.1.28 1.9.07.8.1 1.49.1 2.09L22 12c0 2.19-.16 3.8-.44 4.83-.25.9-.83 1.48-1.73 1.73-.47.13-1.33.22-2.65.28-1.3.07-2.49.1-3.59.1L12 19c-4.19 0-6.8-.16-7.83-.44-.9-.25-1.48-.83-1.73-1.73-.13-.47-.22-1.1-.28-1.9-.07-.8-.1-1.49-.1-2.09L2 12c0-2.19.16-3.8.44-4.83.25-.9.83-1.48 1.73-1.73.47-.13 1.33-.22 2.65-.28 1.3-.07 2.49-.1 3.59-.1L12 5c4.19 0 6.8.16 7.83.44.9.25 1.48.83 1.73 1.73z"/></svg>
    </div>
    <h1>YT<span>Down</span></h1>
  </div>
  <p class="subtitle">Baixe vídeos e áudios do YouTube com qualidade</p>
</header>

<div class="card">
  <div class="input-row">
    <input type="text" id="url" placeholder="Cole o link do YouTube aqui..." />
    <button class="btn-fetch" id="btn-fetch" onclick="fetchInfo()">Buscar</button>
  </div>

  <div class="options-row">
    <div class="radio-btn">
      <input type="radio" name="type" id="type-video" value="video" checked>
      <label for="type-video">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M17 10.5V7a1 1 0 0 0-1-1H4a1 1 0 0 0-1 1v10a1 1 0 0 0 1 1h12a1 1 0 0 0 1-1v-3.5l4 4v-11l-4 4z"/></svg>
        Vídeo (MP4)
      </label>
    </div>
    <div class="radio-btn">
      <input type="radio" name="type" id="type-audio" value="audio">
      <label for="type-audio">
        <svg width="14" height="14" viewBox="0 0 24 24" fill="currentColor"><path d="M12 3v10.55A4 4 0 1 0 14 17V7h4V3h-6z"/></svg>
        Áudio (MP3)
      </label>
    </div>
  </div>

  <div id="preview">
    <img id="thumb" src="" alt="thumbnail" />
    <div class="preview-info">
      <div class="preview-title" id="vtitle"></div>
      <div class="preview-meta" id="vmeta"></div>
    </div>
  </div>

  <div class="formats-wrap" id="formats-wrap">
    <div class="formats-label">Qualidade</div>
    <select id="quality-select"></select>
  </div>

  <button class="btn-download" id="btn-dl" onclick="startDownload()" disabled>
    ↓ Baixar
  </button>

  <div id="status">
    <div class="progress-bar-wrap"><div class="progress-bar" id="bar"></div></div>
    <div class="status-text" id="status-text">Iniciando...</div>
  </div>
</div>

<footer>Usa yt-dlp + ffmpeg · Apenas para uso pessoal</footer>

<script>
let jobId = null;
let pollInterval = null;
let videoInfo = null;

async function fetchInfo() {
  const url = document.getElementById('url').value.trim();
  if (!url) return;

  const btn = document.getElementById('btn-fetch');
  btn.disabled = true;
  btn.textContent = '...';
  hideStatus();
  document.getElementById('preview').classList.remove('show');
  document.getElementById('formats-wrap').classList.remove('show');
  document.getElementById('btn-dl').disabled = true;

  try {
    const res = await fetch('/info', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({url})
    });
    const data = await res.json();

    if (data.error) {
      showStatus(data.error, 'error');
      return;
    }

    videoInfo = data;
    document.getElementById('thumb').src = data.thumbnail || '';
    document.getElementById('vtitle').textContent = data.title;
    document.getElementById('vmeta').textContent = `${data.uploader || ''} · ${data.duration_str || ''}`;
    document.getElementById('preview').classList.add('show');
    populateQualities(data.formats);
    document.getElementById('btn-dl').disabled = false;

  } catch(e) {
    showStatus('Erro ao buscar informações. Verifique o link.', 'error');
  } finally {
    btn.disabled = false;
    btn.textContent = 'Buscar';
  }
}

function populateQualities(formats) {
  const type = document.querySelector('input[name="type"]:checked').value;
  const sel = document.getElementById('quality-select');
  sel.innerHTML = '';

  if (type === 'video') {
    const heights = [...new Set(formats
      .filter(f => f.height)
      .map(f => f.height)
    )].sort((a,b) => b - a);

    if (heights.length === 0) {
      sel.innerHTML = '<option value="best">Melhor qualidade</option>';
    } else {
      heights.forEach(h => {
        const opt = document.createElement('option');
        opt.value = h;
        opt.textContent = `${h}p`;
        sel.appendChild(opt);
      });
    }
    document.getElementById('formats-wrap').classList.add('show');
  } else {
    document.getElementById('formats-wrap').classList.remove('show');
  }
}

document.querySelectorAll('input[name="type"]').forEach(r => {
  r.addEventListener('change', () => {
    if (videoInfo) populateQualities(videoInfo.formats);
  });
});

async function startDownload() {
  const url = document.getElementById('url').value.trim();
  if (!url) return;

  const type = document.querySelector('input[name="type"]:checked').value;
  const quality = document.getElementById('quality-select').value || 'best';

  document.getElementById('btn-dl').disabled = true;
  showStatus('Iniciando download...', '');
  setProgress(0, true);

  try {
    const res = await fetch('/download', {
      method: 'POST',
      headers: {'Content-Type': 'application/json'},
      body: JSON.stringify({url, type, quality})
    });
    const data = await res.json();
    jobId = data.job_id;
    pollInterval = setInterval(pollJob, 800);
  } catch(e) {
    showStatus('Erro ao iniciar download.', 'error');
    document.getElementById('btn-dl').disabled = false;
  }
}

async function pollJob() {
  if (!jobId) return;
  try {
    const res = await fetch(`/status/${jobId}`);
    const data = await res.json();

    if (data.status === 'downloading') {
      const pct = Math.round(data.progress || 0);
      setProgress(pct, false);
      showStatus(`Baixando... ${pct}%`, '');
    } else if (data.status === 'processing') {
      setProgress(90, true);
      showStatus('Processando...', '');
    } else if (data.status === 'done') {
      clearInterval(pollInterval);
      setProgress(100, false);
      showStatus('Pronto! Baixando arquivo...', 'success');
      setTimeout(() => {
        window.location.href = `/file/${jobId}`;
        document.getElementById('btn-dl').disabled = false;
      }, 600);
    } else if (data.status === 'error') {
      clearInterval(pollInterval);
      showStatus(data.message || 'Erro no download.', 'error');
      setProgress(0, false);
      document.getElementById('btn-dl').disabled = false;
    }
  } catch(e) {}
}

function setProgress(pct, indeterminate) {
  const bar = document.getElementById('bar');
  if (indeterminate) {
    bar.classList.add('indeterminate');
    bar.style.width = '';
  } else {
    bar.classList.remove('indeterminate');
    bar.style.width = pct + '%';
  }
}

function showStatus(msg, type) {
  const s = document.getElementById('status');
  const t = document.getElementById('status-text');
  s.classList.add('show');
  t.textContent = msg;
  t.className = 'status-text' + (type ? ' ' + type : '');
}

function hideStatus() {
  document.getElementById('status').classList.remove('show');
}

document.getElementById('url').addEventListener('keydown', e => {
  if (e.key === 'Enter') fetchInfo();
});
</script>
</body>
</html>"""


@app.route('/')
def index():
    return render_template_string(HTML)


@app.route('/info', methods=['POST'])
def info():
    url = request.json.get('url', '')
    try:
        ydl_opts = {'quiet': True, 'no_warnings': True}
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
        
        duration = info.get('duration', 0)
        mins = duration // 60
        secs = duration % 60
        duration_str = f"{mins}:{secs:02d}"

        formats = [
            {'format_id': f['format_id'], 'height': f.get('height'), 'ext': f.get('ext')}
            for f in info.get('formats', [])
            if f.get('vcodec') != 'none'
        ]

        return jsonify({
            'title': info.get('title', ''),
            'thumbnail': info.get('thumbnail', ''),
            'uploader': info.get('uploader', ''),
            'duration_str': duration_str,
            'formats': formats
        })
    except Exception as e:
        return jsonify({'error': str(e)})


@app.route('/download', methods=['POST'])
def download():
    data = request.json
    url = data.get('url', '')
    dl_type = data.get('type', 'video')
    quality = data.get('quality', 'best')

    job_id = str(uuid.uuid4())
    jobs[job_id] = {'status': 'downloading', 'progress': 0}

    thread = threading.Thread(target=do_download, args=(job_id, url, dl_type, quality))
    thread.daemon = True
    thread.start()

    return jsonify({'job_id': job_id})


def do_download(job_id, url, dl_type, quality):
    out_path = os.path.join(DOWNLOAD_DIR, job_id)

    def progress_hook(d):
        if d['status'] == 'downloading':
            total = d.get('total_bytes') or d.get('total_bytes_estimate', 0)
            downloaded = d.get('downloaded_bytes', 0)
            pct = (downloaded / total * 100) if total else 0
            jobs[job_id]['progress'] = pct
        elif d['status'] == 'finished':
            jobs[job_id]['status'] = 'processing'

    try:
        import shutil
        has_ffmpeg = shutil.which('ffmpeg') is not None

        if dl_type == 'audio':
            if has_ffmpeg:
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'outtmpl': out_path + '.%(ext)s',
                    'postprocessors': [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '192',
                    }],
                    'progress_hooks': [progress_hook],
                    'quiet': True,
                }
            else:
                # sem ffmpeg: baixa áudio no formato original (m4a/webm/opus)
                ydl_opts = {
                    'format': 'bestaudio/best',
                    'outtmpl': out_path + '.%(ext)s',
                    'progress_hooks': [progress_hook],
                    'quiet': True,
                }
        else:
            if has_ffmpeg:
                if quality and quality != 'best':
                    fmt = f'bestvideo[height<={quality}]+bestaudio/best[height<={quality}]/best[height<={quality}]'
                else:
                    fmt = 'bestvideo+bestaudio/best'
                ydl_opts = {
                    'format': fmt,
                    'outtmpl': out_path + '.%(ext)s',
                    'merge_output_format': 'mp4',
                    'progress_hooks': [progress_hook],
                    'quiet': True,
                }
            else:
                # sem ffmpeg: baixa o melhor formato único já com áudio+vídeo
                if quality and quality != 'best':
                    fmt = f'best[height<={quality}]/best'
                else:
                    fmt = 'best'
                ydl_opts = {
                    'format': fmt,
                    'outtmpl': out_path + '.%(ext)s',
                    'progress_hooks': [progress_hook],
                    'quiet': True,
                }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            filename = ydl.prepare_filename(info)

        # Find the actual output file
        for ext in ['mp3', 'mp4', 'mkv', 'webm', 'm4a', 'opus', 'ogg', 'aac']:
            candidate = out_path + '.' + ext
            if os.path.exists(candidate):
                jobs[job_id]['file'] = candidate
                jobs[job_id]['filename'] = os.path.basename(candidate)
                break
        else:
            # fallback: search by job_id prefix
            for f in os.listdir(DOWNLOAD_DIR):
                if f.startswith(job_id):
                    jobs[job_id]['file'] = os.path.join(DOWNLOAD_DIR, f)
                    jobs[job_id]['filename'] = f
                    break

        jobs[job_id]['status'] = 'done'

    except Exception as e:
        jobs[job_id]['status'] = 'error'
        jobs[job_id]['message'] = str(e)


@app.route('/status/<job_id>')
def status(job_id):
    return jsonify(jobs.get(job_id, {'status': 'not_found'}))


@app.route('/file/<job_id>')
def file(job_id):
    job = jobs.get(job_id, {})
    if job.get('status') != 'done' or 'file' not in job:
        return 'Arquivo não encontrado', 404

    filepath = job['file']
    filename = job.get('filename', os.path.basename(filepath))

    response = send_file(filepath, as_attachment=True, download_name=filename)
    return response


if __name__ == '__main__':
    app.run(debug=False, port=5555)