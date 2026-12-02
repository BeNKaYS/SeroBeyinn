#!/usr/bin/env python3
"""Opt-in local web view for one SeroBeyinn vault (#371, #423).

Only `serobeyinn.py web` starts it; install, update and hooks never do. It listens on 127.0.0.1
alone and answers only when the Host names this listener (DNS rebinding) and any Origin or
Sec-Fetch-Site is this listener. A single-use launch token opens one browser session: the session
cookie is HttpOnly and SameSite=Strict, and every write also carries that session's CSRF
token. No CORS header is ever sent.

Reads come from the core index through MemoryStore's own gates (visibility, trust, sensitive
folders, index exclusions, source freshness, supersession), so a private or excluded note is
never served. Writes are the CLI's own commands run in-process (task-create, task-update,
companion-compact, sync) under the CLI's locks; this module never writes a vault file itself.
The page is served from this package and fetches nothing from the network.
"""
import argparse
from datetime import datetime
import hmac
import http.client
from http.server import BaseHTTPRequestHandler, HTTPServer
import importlib.util
import json
import os
from pathlib import Path
import re
import secrets
import shlex
import shutil
import socket
import socketserver
import subprocess
import sys
import tempfile
import threading
import time
import unicodedata
import urllib.parse
import urllib.error
import urllib.request
import webbrowser

import serobeyinn_v3_releases as releases
import serobeyinn_v3_web_ui as ui

HOST = '127.0.0.1'
PORTS = tuple(range(7373, 7394))
IDLE_SECONDS = 30 * 60
MAX_BODY = 64 * 1024
MAX_SESSIONS = 16
MAX_TASKS = 500
MAX_RECORD_CHARS = 20000
SEARCH_LIMIT = 20
RECEIPT_DAYS = 14
RECEIPT_LIMIT = 30
# Agent shells export these to subprocesses; the CLI marks that session's edit with them (#212).
SESSION_VARIABLES = ('CLAUDE_CODE_SESSION_ID', 'PI_SESSION_ID')
RUNNING = 'running.json'

SECURITY_HEADERS = (
    ('Content-Security-Policy', "default-src 'none'; script-src 'self'; style-src 'self'; img-src 'self' data:; "
                                "connect-src 'self'; base-uri 'none'; form-action 'self'; frame-ancestors 'none'"),
    ('X-Content-Type-Options', 'nosniff'),
    ('X-Frame-Options', 'DENY'),
    ('Referrer-Policy', 'no-referrer'),
    ('Cross-Origin-Resource-Policy', 'same-origin'),
    ('Cross-Origin-Opener-Policy', 'same-origin'),
    ('Cache-Control', 'no-store'),
)
STATIC = {
    '/app.css': ('text/css; charset=utf-8', ui.APP_CSS),
    '/app.js': ('text/javascript; charset=utf-8', ui.APP_JS),
}


class WebError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status = status
        self.message = message


def load_cli():
    """The CLI this runtime ships: serobeyinn_v3_cli.py when installed, scripts/serobeyinn_v3.py in a checkout."""
    here = Path(__file__).resolve().parent
    for path in (here / 'serobeyinn_v3_cli.py', here.parents[2] / 'scripts' / 'serobeyinn_v3.py'):
        if path.is_file():
            spec = importlib.util.spec_from_file_location('serobeyinn_web_cli', path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            return module
    raise RuntimeError('SeroBeyinn CLI bulunamadı')


def _line(value, limit):
    """One trimmed line of user text; NFC so a decomposed Turkish letter stays one character."""
    if value is None:
        return ''
    if not isinstance(value, str):
        raise WebError(400, 'Metin alanı bekleniyordu')
    return unicodedata.normalize('NFC', ' '.join(value.split()))[:limit]


def _slug(text):
    folded = unicodedata.normalize('NFKD', text.replace('ı', 'i').replace('İ', 'I'))
    folded = ''.join(char for char in folded if not unicodedata.combining(char)).lower()
    return re.sub(r'[^a-z0-9]+', '-', folded).strip('-')[:48].strip('-') or 'gorev'


def _title(record):
    title = record.get('title')
    if isinstance(title, str) and title.strip():
        return title.strip()[:200]
    for line in str(record.get('text') or '').splitlines():
        line = line.strip().lstrip('#').strip()
        if line:
            return line[:200]
    return Path(str(record.get('source') or '')).stem[:200]


def _snippet(text, query, width=240):
    text = ' '.join(str(text or '').split())
    words = [word for word in re.findall(r'\w+', query) if len(word) >= 2]
    match = None
    for word in sorted(words, key=len, reverse=True):
        # re.IGNORECASE folds ı/i/I/İ without changing the text's length (str.lower() would).
        match = re.search(re.escape(word), text, re.IGNORECASE)
        if match:
            break
    start = max(0, match.start() - width // 3) if match else 0
    piece = text[start:start + width]
    return ('…' if start else '') + piece + ('…' if start + width < len(text) else '')


def _text(value):
    return value if isinstance(value, str) else None


_GRAPH_SKIP = {'.git', '.obsidian', '.serobeyinn-state', 'node_modules', 'graft', 'attachments'}
_WIKI_RE = re.compile(r'\[\[([^\]\n]+)\]\]')
_MD_LINK_RE = re.compile(r'(?<!!)\[[^\]\n]*\]\(\s*<?([^()<>\s]+)>?\s*(?:"[^"]*")?\s*\)')


def _visible_notes(core):
    """Vault Markdown kaynakları; retrieval ile aynı gizlilik, güven ve tazelik kapısından geçer."""
    store = core.store()
    records = store._records()
    superseded = store._superseded_ids(records)
    eligible, _ = store._eligible('internal', records=records)
    return {record['source']: record for record in eligible
            if record['id'] not in superseded and isinstance(record.get('source'), str)
            and record['source'].endswith('.md')}


def _graph(core):
    """Vault Markdown notları ve aralarındaki bağlantılar; yalnız dizinden görünen notlar girer."""
    vault = Path(core.vault).resolve()
    nodes, by_key, edges, files = {}, {}, set(), []
    for rel in sorted(_visible_notes(core)):
        path = vault / rel
        parts = rel.split('/')
        if any(part.startswith('.') or part in _GRAPH_SKIP for part in parts[:-1]) or not path.is_file():
            continue
        files.append((rel, path))
        by_key.setdefault(rel[:-3].casefold(), rel)
        by_key.setdefault(path.stem.casefold(), rel)
    for rel, path in files:
        try:
            text = path.read_text(encoding='utf-8', errors='replace')
        except OSError:
            continue
        title = next((line[2:].strip() for line in text.splitlines() if line.startswith('# ')), path.stem)
        parts = rel.split('/')
        nodes[rel] = {'id': rel, 'baslik': title, 'tur': parts[0] if len(parts) > 1 else 'kök'}
        folder = rel.rsplit('/', 1)[0] if '/' in rel else ''
        targets = [match.group(1).split('|')[0].split('#')[0].split('^')[0].strip()
                   for match in _WIKI_RE.finditer(text)]
        for match in _MD_LINK_RE.finditer(text):
            target = urllib.parse.unquote(match.group(1).split('#')[0]).strip()
            if not target or re.match(r'[A-Za-z][A-Za-z0-9+.-]*:', target):
                continue
            target = os.path.normpath(os.path.join(folder, target)).replace('\\', '/')
            targets.append(target[2:] if target.startswith('./') else target)
        for target in targets:
            key = target.casefold()
            dest = by_key.get(key) or by_key.get(key[:-3] if key.endswith('.md') else key)
            if dest and dest != rel:
                edges.add((rel, dest))
    return {'dugumler': list(nodes.values()),
            'kenarlar': [{'kaynak': source, 'hedef': target} for source, target in sorted(edges)]}


def _note(core, relative):
    """Graf düğümünün ham Markdown metni; yalnız dizinden görünen bir yol açılır."""
    vault = Path(core.vault).resolve()
    if not isinstance(relative, str) or not relative.strip():
        raise WebError(400, 'Not yolu gerekli')
    target = (vault / relative).resolve()
    try:
        rel = target.relative_to(vault).as_posix()
    except ValueError:
        raise WebError(400, 'Kasa dışı yol')
    parts = rel.split('/')
    if any(part.startswith('.') or part in _GRAPH_SKIP for part in parts):
        raise WebError(403, 'Bu not gösterilmiyor')
    if target.suffix.lower() != '.md' or not target.is_file():
        raise WebError(404, 'Not bulunamadı')
    if rel not in _visible_notes(core):
        raise WebError(404, 'Kayıt bulunamadı ya da bu görünümde gösterilmiyor')
    text = target.read_text(encoding='utf-8', errors='replace')
    return {'yol': rel, 'metin': text[:200000], 'kisaltildi': len(text) > 200000}


def task_view(record):
    priority = record.get('priority')
    return {
        'id': record['id'], 'baslik': _title(record), 'durum': _text(record.get('status')),
        'proje': _text(record.get('project')), 'sorumlu': _text(record.get('owner')),
        'oncelik': None if priority is None or isinstance(priority, (dict, list)) else str(priority)[:40],
        'bitis': _text(record.get('due_at')), 'revizyon': record.get('revision'),
        'kaynak': record.get('source'), 'guncelleme': _text(record.get('updated_at')),
        'kati': record.get('completion_contract') == 'strict',
        'ozet': ' '.join(str(record.get('text') or '').split())[:280],
    }


# --- sero-mem köprüsü ---------------------------------------------------------
# sero-mem ayrı bir yerel işçidir (varsayılan 127.0.0.1:37703). Adres ve port sabittir; tarayıcıdan ya da
# istekten hiçbir URL alınmaz. Kapalıysa 2 sn içinde "kapalı" döner ve SeroBeyinn etkilenmez.
SEROMEM_TIMEOUT = 2.0
SEROMEM_DEFAULT_PORT = 37703
SEROMEM_MAX_BYTES = 2 * 1024 * 1024
SEROMEM_NOTE_DIR = 'knowledge/sero-mem'
SEROMEM_REPO = 'https://github.com/BeNKaYS/sero-mem'


def _seromem_port():
    try:
        raw = json.loads((Path.home() / '.sero-mem' / 'settings.json').read_text(encoding='utf-8'))
        value = int(str(raw.get('CLAUDE_MEM_WORKER_PORT', SEROMEM_DEFAULT_PORT)).strip())
    except (OSError, ValueError, TypeError, AttributeError):
        return SEROMEM_DEFAULT_PORT
    return value if 0 < value < 65536 else SEROMEM_DEFAULT_PORT


def _seromem(method, path, params=None, payload=None):
    """One request to the local sero-mem worker; (True, data) or (False, short reason). Never raises."""
    url = f'http://127.0.0.1:{_seromem_port()}{path}'
    if params:
        url += '?' + urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, '')})
    body = json.dumps(payload, ensure_ascii=False).encode('utf-8') if payload is not None else None
    request = urllib.request.Request(url, data=body, method=method,
                                     headers={'Content-Type': 'application/json', 'Accept': 'application/json'})
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # a system proxy must never see this
    try:
        with opener.open(request, timeout=SEROMEM_TIMEOUT) as answer:
            raw = answer.read(SEROMEM_MAX_BYTES + 1)
    except urllib.error.HTTPError as exc:
        return False, f'sero-mem HTTP {exc.code} döndürdü'
    except (OSError, ValueError, http.client.HTTPException):
        return False, 'sero-mem kapalı ya da yanıt vermiyor'
    if len(raw) > SEROMEM_MAX_BYTES:
        return False, 'sero-mem yanıtı çok büyük'
    try:
        return True, json.loads(raw.decode('utf-8') or 'null')
    except (UnicodeDecodeError, ValueError):
        return False, 'sero-mem geçersiz yanıt verdi'


def _int_param(query, name, default, low, high):
    try:
        value = int((query.get(name) or [default])[0])
    except (TypeError, ValueError):
        value = default
    return max(low, min(high, value))


def _seromem_list(path, query, extra=None):
    params = {'limit': _int_param(query, 'limit', 50, 1, 200), 'offset': _int_param(query, 'offset', 0, 0, 100000),
              'project': _line((query.get('project') or [''])[0], 120)}
    params.update(extra or {})
    ok, data = _seromem('GET', path, params)
    return {'acik': True, 'veri': data} if ok else {'acik': False, 'mesaj': data}


def seromem_status():
    ok, health = _seromem('GET', '/api/health')
    if not ok:
        return {'acik': False, 'mesaj': health, 'port': _seromem_port(),
                'kurulu': (Path.home() / '.sero-mem').is_dir(), 'depo': SEROMEM_REPO}
    out = {'acik': True, 'port': _seromem_port(), 'saglik': health}
    ok, stats = _seromem('GET', '/api/stats')
    if ok:
        out['istatistik'] = stats
    ok, projects = _seromem('GET', '/api/projects')
    if ok:
        out['projeler'] = projects
    return out


def seromem_search(query):
    text = _line((query.get('q') or [''])[0], 200)
    if len(text) < 2:
        raise WebError(400, 'En az 2 harf yaz')
    ok, data = _seromem('GET', '/api/search', {'query': text, 'limit': _int_param(query, 'limit', 20, 1, 50), 'format': 'json'})
    return {'acik': True, 'veri': data} if ok else {'acik': False, 'mesaj': data}


LEDGER_LIMIT = 2000


def _ledger_path(core):
    return core.state / 'web' / 'seromem-aktarim.json'


def _ledger_read(core):
    try:
        data = json.loads(_ledger_path(core).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return []
    return [row for row in data if isinstance(row, dict)] if isinstance(data, list) else []


def _ledger_write(core, rows):
    """The import/delete history lives in the private state folder, never in the vault."""
    directory = core.state / 'web'
    directory.mkdir(parents=True, exist_ok=True, mode=0o700)
    handle, name = tempfile.mkstemp(prefix='aktarim-', suffix='.json', dir=directory)
    try:
        with os.fdopen(handle, 'w', encoding='utf-8') as stream:
            json.dump(rows[-LEDGER_LIMIT:], stream, ensure_ascii=False, indent=1)
        os.replace(name, _ledger_path(core))
    finally:
        try:
            os.unlink(name)
        except OSError:
            pass


def seromem_ledger(core):
    return {'kayitlar': list(reversed(_ledger_read(core)))}


def seromem_export(core, data):
    """One sero-mem record as a new human note under knowledge/sero-mem/ (note-create never overwrites)."""
    title = _line(data.get('baslik'), 160)
    text = data.get('metin')
    if not title or not isinstance(text, str) or not text.strip():
        raise WebError(400, 'Başlık ve metin gerekli')
    text = unicodedata.normalize('NFC', text.strip())[:20000]
    if text.lstrip().startswith('---'):
        raise WebError(400, 'Metin --- ile başlayamaz')
    kind_key = 'summary' if data.get('tur') == 'summary' else 'observation'
    ident = _line(str(data.get('kimlik') if data.get('kimlik') is not None else ''), 80)
    rows = _ledger_read(core)
    if ident and any(r.get('durum') == 'aktarildi' and r.get('tur') == kind_key and r.get('kimlik') == ident for r in rows):
        raise WebError(409, 'Bu kayıt zaten kasaya aktarılmış')
    kind = 'özet' if kind_key == 'summary' else 'gözlem'
    suffix = secrets.token_hex(3)
    source = f'{SEROMEM_NOTE_DIR}/{_slug(title)}-{suffix}.md'
    footer = f'\n\n---\n*Kaynak: sero-mem {kind}' + (f' #{ident}' if ident else '') + '*\n'
    metadata = {'title': title, 'tags': ['sero-mem']}
    project = _line(data.get('proje'), 80)
    if project:
        metadata['project'] = project
    result = core.run_json('note-create', {'source': source, 'text': text + footer, 'metadata': metadata})
    row = {'id': f'{time.strftime("%Y%m%d%H%M%S")}-{suffix}', 'kimlik': ident, 'tur': kind_key, 'baslik': title, 'proje': project,
           'yol': source, 'tarih': time.strftime('%Y-%m-%d %H:%M:%S'), 'durum': 'aktarildi'}
    rows.append(row)
    _ledger_write(core, rows)
    return {'durum': 'aktarildi', 'yol': source, 'kayit': row,
            'sonuc': _text(result.get('status')) if isinstance(result, dict) else ''}


def _hide_key(data):
    kind = 'summary' if data.get('tur') == 'summary' else 'observation'
    ident = _line(str(data.get('kimlik') if data.get('kimlik') is not None else ''), 80)
    if not ident:
        raise WebError(400, 'Kayıt kimliği gerekli')
    return kind, ident


def seromem_hide(core, data):
    """Remember a sero-mem record the person does not want listed again (state folder only)."""
    kind, ident = _hide_key(data)
    rows = _ledger_read(core)
    row = next((r for r in rows if r.get('durum') == 'gizli' and r.get('tur') == kind and r.get('kimlik') == ident), None)
    if row is None:
        row = {'id': f'{time.strftime("%Y%m%d%H%M%S")}-{secrets.token_hex(3)}', 'kimlik': ident, 'tur': kind,
               'baslik': _line(data.get('baslik'), 160), 'proje': _line(data.get('proje'), 80),
               'tarih': time.strftime('%Y-%m-%d %H:%M:%S'), 'durum': 'gizli'}
        rows.append(row)
        _ledger_write(core, rows)
    return {'durum': 'gizlendi', 'kayit': row}


def seromem_unhide(core, data):
    kind, ident = _hide_key(data)
    rows = _ledger_read(core)
    kept = [r for r in rows if not (r.get('durum') == 'gizli' and r.get('tur') == kind and r.get('kimlik') == ident)]
    if len(kept) != len(rows):
        _ledger_write(core, kept)
    return {'durum': 'geri_getirildi'}


def seromem_delete(core, data):
    """Delete a note this bridge created. Only a ledger entry under knowledge/sero-mem/ qualifies; the bytes are
    copied to the private state folder first, the file goes under the vault-wide note lock, and the index is refreshed."""
    ident = data.get('id')
    rows = _ledger_read(core)
    row = next((r for r in rows if isinstance(ident, str) and r.get('id') == ident and r.get('durum') == 'aktarildi'), None)
    if row is None:
        raise WebError(404, 'Aktarım kaydı bulunamadı ya da zaten silinmiş')
    source = row.get('yol')
    if not isinstance(source, str) or not source.startswith(SEROMEM_NOTE_DIR + '/') or '..' in source.split('/'):
        raise WebError(400, 'Yalnız knowledge/sero-mem/ altındaki aktarılmış notlar silinebilir')
    target = core.vault / source
    backup_name = None
    import serobeyinn_v3_notes as notes
    try:
        with notes.vault_locked(core.vault):
            if target.is_symlink() or target.resolve().parent != (core.vault / SEROMEM_NOTE_DIR).resolve():
                raise WebError(400, 'Not yolu geçersiz')
            if target.is_file():
                directory = core.state / 'web' / 'silinen'
                directory.mkdir(parents=True, exist_ok=True, mode=0o700)
                backup = directory / (row['id'] + '-' + target.name)
                backup.write_bytes(target.read_bytes())
                backup_name = backup.name
                target.unlink()
    except OSError as exc:
        raise WebError(500, 'Not silinemedi: ' + exc.__class__.__name__)
    row['durum'] = 'silindi'
    row['silme_tarihi'] = time.strftime('%Y-%m-%d %H:%M:%S')
    if backup_name:
        row['yedek'] = backup_name
    _ledger_write(core, rows)
    warning = ''
    try:
        core.sync()
    except WebError as exc:
        warning = 'Not silindi ama dizin yenilenemedi: ' + exc.message
    return {'durum': 'silindi', 'kayit': row, 'uyari': warning}


def seromem_push(core, data):
    """A visible vault note sent to sero-mem (POST /api/memory/save)."""
    note = _note(core, data.get('yol'))  # same visibility gate as the graph panel
    text = note['metin'][:20000]
    title = _line(data.get('baslik'), 160) or Path(note['yol']).stem
    project = _line(data.get('proje'), 120) or 'SeroBeyinn'
    ok, answer = _seromem('POST', '/api/memory/save', payload={'text': text, 'title': title, 'project': project})
    if not ok:
        raise WebError(502, answer)
    return {'durum': 'gonderildi', 'yol': note['yol'], 'yanit': answer if isinstance(answer, (dict, list, str, int)) else None}


# --- NAS yedekleme (SSH + rsync --link-dest) ----------------------------------
# Yalnız kullanıcı düğmeye bastığında NAS'a bağlanır; parola saklamaz, makine-yerel ayar
# dosyasında (state/web/nas-backup.json, 0600) yalnız bağlantı bilgisi ve geçmiş özeti tutulur.
NAS_DEFAULT_CONFIG = {
    'host': '192.168.1.126',
    'port': 9222,
    'kullanici': 'benkays',
    'hedef_yol': '/Volume1/SeroBeyinn',
    'anahtar_yolu': '~/.ssh/serobeyinn_nas_ed25519',
    'saklama': 30,
}
NAS_EXCLUDES = (
    '.serobeyinn-note-write/',
    '**/.serobeyinn-compact.lock',
    '.DS_Store',
    '.Trash/',
    '.Spotlight-V100',
)
NAS_HOST_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]{0,252}$')
NAS_USER_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._-]{0,63}$')
NAS_PATH_RE = re.compile(r'^/[A-Za-z0-9._/+ -]{1,240}$')
NAS_KEY_RE = re.compile(r'^[A-Za-z0-9~._/\\:@ -]{1,240}$')
NAS_SNAPSHOT_RE = re.compile(r'^\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}$')
NAS_REMOTE_RSYNC_RE = re.compile(r'^/[A-Za-z0-9._/-]{1,120}$')
NAS_HISTORY_LIMIT = 20


def _nas_now_iso():
    return datetime.now().astimezone().isoformat(timespec='seconds')


def _nas_validate_config(raw, existing=None):
    base = dict(NAS_DEFAULT_CONFIG)
    if isinstance(existing, dict):
        base.update({k: v for k, v in existing.items() if k in NAS_DEFAULT_CONFIG})
    if isinstance(raw, dict):
        for key in NAS_DEFAULT_CONFIG:
            if key in raw and raw[key] is not None:
                base[key] = raw[key]
    host = str(base.get('host', '')).strip()
    if not NAS_HOST_RE.match(host):
        raise WebError(400, 'Geçersiz NAS adresi (yalnız IP veya alan adı girin)')
    raw_port = base.get('port', 22)
    try:
        port = int(raw_port)
    except (TypeError, ValueError):
        raise WebError(400, 'Port 1 ile 65535 arasında bir sayı olmalı')
    if not 1 <= port <= 65535:
        raise WebError(400, 'Port 1 ile 65535 arasında olmalı')
    user = str(base.get('kullanici', '')).strip()
    if not NAS_USER_RE.match(user):
        raise WebError(400, 'Geçersiz SSH kullanıcı adı')
    target = str(base.get('hedef_yol', '')).strip().rstrip('/')
    if not target or not NAS_PATH_RE.match(target) or '..' in Path(target).parts:
        raise WebError(400, 'Geçersiz NAS hedef klasörü (ör. /Volume1/SeroBeyinn)')
    key_path = str(base.get('anahtar_yolu', '')).strip()
    if key_path:
        if key_path.startswith('-') or not NAS_KEY_RE.match(key_path) or '..' in Path(key_path).parts:
            raise WebError(400, 'Geçersiz SSH anahtar yolu')
    raw_keep = base.get('saklama', 30)
    try:
        keep = int(raw_keep)
    except (TypeError, ValueError):
        raise WebError(400, 'Saklama adedi 0 ile 365 arasında bir sayı olmalı')
    if not 0 <= keep <= 365:
        raise WebError(400, 'Saklama adedi 0 ile 365 arasında olmalı (0 = sınırsız)')
    return {
        'host': host,
        'port': port,
        'kullanici': user,
        'hedef_yol': target,
        'anahtar_yolu': key_path,
        'saklama': keep,
    }


def _nas_expand_key(key_path):
    if not key_path:
        return None
    return str(Path(os.path.expanduser(key_path)))


def _nas_find_local_rsync():
    for candidate in ('/opt/homebrew/bin/rsync', '/usr/local/bin/rsync'):
        if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
            return candidate
    return shutil.which('rsync')


def _nas_ssh_opts(cfg):
    opts = [
        '-p', str(cfg['port']),
        '-o', 'BatchMode=yes',
        '-o', 'ConnectTimeout=10',
        '-o', 'ServerAliveInterval=15',
        '-o', 'ServerAliveCountMax=3',
        '-o', 'StrictHostKeyChecking=accept-new',
    ]
    key = _nas_expand_key(cfg.get('anahtar_yolu', ''))
    if key:
        if not Path(key).is_file():
            raise WebError(400, f"SSH anahtar dosyası bulunamadı: {cfg['anahtar_yolu']}")
        opts.extend(['-i', key, '-o', 'IdentitiesOnly=yes'])
    return opts


def _nas_run_ssh(cfg, remote_script, timeout=30):
    ssh_bin = shutil.which('ssh')
    if not ssh_bin:
        raise WebError(400, 'Bu makinede ssh komutu bulunamadı')
    opts = _nas_ssh_opts(cfg)
    cmd = [ssh_bin, *opts, f"{cfg['kullanici']}@{cfg['host']}", '--', remote_script]
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, stdin=subprocess.DEVNULL)
    except subprocess.TimeoutExpired:
        raise WebError(504, f"NAS bağlantısı zaman aşımına uğradı ({cfg['host']}:{cfg['port']})")
    except OSError as exc:
        raise WebError(500, 'SSH çalıştırılamadı: ' + str(exc)[:200])


def _nas_parse_rsync_stats(output):
    def _num(patterns):
        for pat in patterns:
            m = re.search(pat, output or '', re.IGNORECASE)
            if m:
                digits = re.sub(r'[^0-9]', '', m.group(1))
                if digits:
                    return int(digits)
        return None

    return {
        'toplam_dosya': _num((r'Number of files:\s*([0-9,.\s]+)',)),
        'aktarilan_dosya': _num((
            r'Number of regular files transferred:\s*([0-9,.\s]+)',
            r'Number of files transferred:\s*([0-9,.\s]+)',
        )),
        'toplam_bayt': _num((r'Total file size:\s*([0-9,.\s]+)',)),
        'aktarilan_bayt': _num((r'Total transferred file size:\s*([0-9,.\s]+)',)),
    }


def _nas_parse_probe(stdout):
    info = {'rsync': None, 'yazma': False, 'latest': None, 'snapshotlar': [], 'disk_toplam_kb': None, 'disk_bos_kb': None}
    for raw in (stdout or '').splitlines():
        line = raw.strip()
        if line.startswith('RSYNC='):
            val = line[6:].strip()
            if NAS_REMOTE_RSYNC_RE.match(val):
                info['rsync'] = val
        elif line == 'WRITE=OK':
            info['yazma'] = True
        elif line.startswith('LATEST='):
            val = line[7:].strip()
            if NAS_SNAPSHOT_RE.match(val):
                info['latest'] = val
        elif line.startswith('SNAP='):
            val = line[5:].strip()
            if NAS_SNAPSHOT_RE.match(val):
                info['snapshotlar'].append(val)
        elif line.startswith('DISK='):
            parts = line[5:].strip().split(':')
            if len(parts) == 2 and parts[0].isdigit() and parts[1].isdigit():
                info['disk_toplam_kb'] = int(parts[0])
                info['disk_bos_kb'] = int(parts[1])
    info['snapshotlar'] = sorted(set(info['snapshotlar']), reverse=True)
    return info


def _nas_ssh_error_message(result, cfg):
    detail = ((result.stderr or '') + '\n' + (result.stdout or '')).strip()
    low = detail.lower()
    if 'permission denied' in low or 'publickey' in low:
        return f"SSH kimlik doğrulaması reddedildi ({cfg['kullanici']}@{cfg['host']}). Anahtarın NAS'a eklendiğini doğrulayın."
    if 'connection refused' in low:
        return f"SSH bağlantısı reddedildi ({cfg['host']}:{cfg['port']}). TerraMaster'da SSH servisinin açık olduğunu kontrol edin."
    if 'no route to host' in low or 'network is unreachable' in low or 'timed out' in low:
        return f"NAS'a ulaşılamadı ({cfg['host']}). Aynı yerel ağda olduğunuzu kontrol edin."
    if 'NO_RSYNC' in detail:
        return "NAS üzerinde rsync komutu bulunamadı."
    if 'NO_DIR' in detail:
        return f"NAS hedef klasörü oluşturulamadı: {cfg['hedef_yol']}"
    if 'NO_WRITE' in detail:
        return f"NAS hedef klasörüne yazma izni yok: {cfg['hedef_yol']}"
    return ('SSH hatası: ' + detail.splitlines()[-1][:220]) if detail else f'SSH komutu hata koduyla döndü ({result.returncode})'


class Core:
    """The vault's own CLI and engine. Every read and write in this module goes through them."""

    def __init__(self, vault, state, cli=None):
        self.vault = Path(vault).resolve()
        self.state = Path(state).resolve()
        self.cli = cli or load_cli()
        self.cli._ensure_scripts_path()
        self.engine = self.cli.load_engine()
        import serobeyinn_v3_sync
        self.statuses = tuple(serobeyinn_v3_sync.TASK_STATUSES)
        self.started_version = self.version()
        self._backup_lock = threading.Lock()
        self._backup_thread = None
        self._backup_job = {'calisiyor': False, 'asama': 'bosta', 'mesaj': '', 'baslangic': None, 'bitis': None, 'snapshot': None}

    def version(self):
        try:
            return (self.vault / '.serobeyinn-version').read_text(encoding='utf-8').strip()[:40] or None
        except OSError:
            return None

    def runtime_changed(self):
        """An update or rollback replaced the vault's code while this process holds the old one."""
        return releases.pending_transaction(self.state) or self.version() != self.started_version

    def run(self, *arguments):
        """One CLI command in this process, exactly as `serobeyinn.py <command>` would run it.

        A server started from a Claude Code or Pi shell tool inherits CLAUDE_CODE_SESSION_ID or
        PI_SESSION_ID, and the CLI would mark a write from this page as that agent session's edit
        (the Stop receipt reminder, #212). The page is a person's, not the session's, so both
        variables are out of view meanwhile; the server is single-threaded, so no other command
        sees the gap.
        """
        sessions = {name: os.environ.pop(name) for name in SESSION_VARIABLES if name in os.environ}
        try:
            result, code = self.cli.main(['--vault', str(self.vault), '--state', str(self.state), *arguments],
                                         return_result=True)
        finally:
            os.environ.update(sessions)
        if code:
            error = result if isinstance(result, dict) else {}
            name, message = str(error.get('error') or ''), str(error.get('message') or 'işlem tamamlanamadı')
            status = 409 if 'Conflict' in name else 400 if name in ('ValueError', 'KeyError', 'SystemExit') else 500
            raise WebError(status, message[:400])
        return result

    def run_json(self, command, payload):
        """A JSON-input CLI command; the request file stays in the private state folder."""
        directory = self.state / 'web'
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        handle, name = tempfile.mkstemp(prefix='istek-', suffix='.json', dir=directory)
        try:
            with os.fdopen(handle, 'w', encoding='utf-8') as stream:
                json.dump(payload, stream, ensure_ascii=False)
            return self.run(command, '--file', name)
        finally:
            try:
                os.unlink(name)
            except OSError:
                pass

    def store(self):
        try:
            return self.engine.MemoryStore(self.state, self.vault, read_only=True)
        except ValueError:
            raise WebError(503, 'Dizin henüz hazır değil; önce Eşitle düğmesini kullan ya da serobeyinn.py sync çalıştır.')

    @staticmethod
    def _row(store, ident):
        with store._connect() as db:
            row = db.execute('SELECT payload FROM records WHERE id=?', (ident,)).fetchone()
        return json.loads(row[0]) if row else None

    def visible_task(self, ident):
        """A task only when retrieval itself would deliver it: never a private or stale one."""
        store = self.store()
        record = self._row(store, ident) if isinstance(ident, str) else None
        if not record or record.get('kind') != 'task':
            return None
        eligible, _ = store._eligible('internal', records=[record])
        return eligible[0] if eligible and record['id'] not in store._superseded_ids() else None

    def tasks(self):
        from serobeyinn_v3_workspaces import list_workspaces
        store = self.store()
        records = store._records()
        superseded = store._superseded_ids(records)
        tasks = [record for record in records if record.get('kind') == 'task' and record['id'] not in superseded]
        eligible, stale = store._eligible('internal', records=tasks)
        order = {status: index for index, status in enumerate(self.statuses)}
        eligible.sort(key=lambda r: (order.get(r.get('status'), len(order)), str(r.get('due_at') or '9999'),
                                     _title(r).casefold()))
        return {'gorevler': [task_view(r) for r in eligible[:MAX_TASKS]], 'toplam': len(eligible),
                'kisaltildi': len(eligible) > MAX_TASKS, 'eski': stale, 'durumlar': list(self.statuses),
                'projeler': [workspace['id'] for workspace in list_workspaces(self.vault)]}

    def search(self, query):
        query = _line(query, 200)
        if len(query) < 2:
            return {'sonuclar': []}
        found = self.store().candidates(query, audience='internal', limit=SEARCH_LIMIT)
        return {'sonuclar': [{'id': r['id'], 'baslik': _title(r), 'kaynak': r.get('source'),
                              'tur': _text(r.get('kind')), 'durum': _text(r.get('status')),
                              'ozet': _snippet(r.get('text'), query)} for r in found]}

    def record(self, ident):
        store = self.store()
        record = self._row(store, ident) if isinstance(ident, str) and ident else None
        eligible, _ = store._eligible('internal', records=[record]) if record else ([], 0)
        if not eligible or record['id'] in store._superseded_ids():
            raise WebError(404, 'Kayıt bulunamadı ya da bu görünümde gösterilmiyor')
        text = str(eligible[0].get('text') or '')
        return {'id': record['id'], 'baslik': _title(record), 'kaynak': record.get('source'),
                'tur': _text(record.get('kind')), 'metin': text[:MAX_RECORD_CHARS],
                'kisaltildi': len(text) > MAX_RECORD_CHARS}

    def receipts(self):
        store = self.store()
        from serobeyinn_v3_projections import recent_receipts  # withholds private and missing refs itself
        with store._connect() as db:
            result = recent_receipts(db, days=RECEIPT_DAYS, limit=RECEIPT_LIMIT, vault=self.vault)
        items = [{'zaman': item.get('created_at'), 'ozet': str(item.get('summary') or '')[:2000],
                  'ozet_gizli': bool(item.get('summary_withheld')), 'kaynaklar': list(item.get('refs') or [])[:20],
                  'gizlenen': item.get('refs_withheld') or {}} for item in result.get('items', [])]
        return {'makbuzlar': items, 'toplam': result.get('total', 0), 'gun': RECEIPT_DAYS}

    def review(self):
        triage_res = self.run('triage')
        store = self.store()
        records = store._records()
        superseded = store._superseded_ids(records)
        eligible, _ = store._eligible('internal', records=records)
        eligible = [record for record in eligible if record['id'] not in superseded]
        by_source = {record['source']: record['id'] for record in eligible if record.get('source')}

        def with_preview(rows):
            return [dict(row, record_id=by_source[row['path']]) if row.get('path') in by_source else row
                    for row in rows]

        drafts = []
        for r in eligible:
            status = str(r.get('status') or '').strip().casefold()
            if status in ('taslak', 'draft', 'proposed'):
                drafts.append(r)
        drafts.sort(key=lambda r: str(r.get('created_at') or r.get('updated_at') or '9999'))
        taslaklar = [{
            'id': r['id'],
            'baslik': _title(r),
            'kaynak': r.get('source'),
            'durum': _text(r.get('status')),
            'tarih': _text(r.get('created_at') or r.get('updated_at')),
        } for r in drafts]
        tasks = triage_res.get('tasks') or {}
        return {
            'inbox': triage_res.get('inbox'),
            'bayat_konular': with_preview(triage_res.get('threads', {}).get('stale_threads', [])),
            'gorevler': dict(tasks, stale_tasks=with_preview(tasks.get('stale_tasks', []))),
            'taslaklar': taslaklar,
        }

    def doctor(self):
        result = self.run('doctor')
        hygiene = result.get('companion_hygiene') if isinstance(result.get('companion_hygiene'), dict) else {}
        updates = result.get('updates') if isinstance(result.get('updates'), dict) else {}
        completion = result.get('task_completion') if isinstance(result.get('task_completion'), dict) else {}
        return {'durum': _text(result.get('status')), 'bekleyen_olay': result.get('pending_events'),
                'ayiklanan_gizli': result.get('secrets_redacted'), 'guncelleme': _text(updates.get('status')),
                'otomatik_model': bool(result.get('automatic_model_calls')),
                'kati_gorev_sorunu': completion.get('strict_issue_count', 0),
                'hafiza': {'durum': _text(hygiene.get('status')), 'asan': list(hygiene.get('over_limit') or [])}}

    def memory(self):
        result = self.run('companion-compact', '--dry-run')
        directory = _text(result.get('directory'))
        try:
            visible = _visible_notes(self)
        except WebError:
            visible = {}
        files = []
        seen = set()
        for name, entry in sorted((result.get('files') or {}).items()):
            if isinstance(entry, dict):
                rel = f'{directory}/{name}' if directory else name
                seen.add(name)
                files.append({'ad': name, 'karakter': entry.get('chars'), 'sinir': entry.get('limit'),
                              'durum': _text(entry.get('status')), 'tasinacak': entry.get('moved_chars'),
                              'yol': rel if rel in visible else None})
        core_files = []
        if directory:
            prefix = directory.rstrip('/') + '/'
            for rel in sorted(visible):
                if not rel.startswith(prefix):
                    continue
                name = rel[len(prefix):]
                if '/' in name or name in seen:
                    continue
                path = self.vault / rel
                try:
                    chars = len(path.read_text(encoding='utf-8', errors='replace'))
                except OSError:
                    chars = None
                core_files.append({'ad': name, 'yol': rel, 'karakter': chars})
        return {'durum': _text(result.get('status')), 'dizin': directory, 'dosyalar': files,
                'cekirdek': core_files, 'neden': _text(result.get('reason'))}

    def create_task(self, data):
        title = _line(data.get('baslik'), 160)
        owner = _line(data.get('sorumlu'), 80)
        project = _line(data.get('proje'), 80)
        body = data.get('aciklama')
        if body is not None and not isinstance(body, str):
            raise WebError(400, 'Açıklama metin olmalı')
        body = unicodedata.normalize('NFC', (body or '').strip())[:4000] or title
        status = data.get('durum') or 'inbox'
        if not title or not owner:
            raise WebError(400, 'Başlık ve sorumlu gerekli')
        if status not in self.statuses:
            raise WebError(400, 'Geçersiz durum')
        if body.lstrip().startswith('---'):
            raise WebError(400, 'Açıklama --- ile başlayamaz')
        stamp = time.strftime('%Y%m%d')
        suffix = secrets.token_hex(3)
        metadata = {'id': f'web-{stamp}-{suffix}', 'title': title, 'status': status, 'owner': owner}
        if project:
            metadata['project'] = project
        source = f'tasks/{_slug(title)}-{suffix}.md'
        record = self.run_json('task-create', {'source': source, 'text': body, 'metadata': metadata})
        return {'durum': 'olusturuldu', 'gorev': task_view(record)}

    def set_status(self, data):
        ident, revision, status = data.get('id'), data.get('revizyon'), data.get('durum')
        if type(revision) is not int or status not in self.statuses:
            raise WebError(400, 'Görev, revizyon ve geçerli durum gerekli')
        if not self.visible_task(ident):
            raise WebError(404, 'Görev bulunamadı ya da bu görünümde gösterilmiyor')
        record = self.run_json('task-update', {'id': ident, 'expected_revision': revision, 'changes': {'status': status}})
        return {'durum': 'guncellendi', 'gorev': task_view(record)}

    def sync(self):
        result = self.run('sync')
        return {'durum': _text(result.get('status')), 'dizinlenen': result.get('indexed'),
                'uyari': len(result.get('warnings') or []), 'cakisma': len(result.get('conflicts') or [])}

    def compact(self):
        result = self.run('companion-compact')
        moved = {name: entry.get('status') for name, entry in (result.get('files') or {}).items() if isinstance(entry, dict)}
        return {'durum': _text(result.get('status')), 'dosyalar': moved, 'neden': _text(result.get('reason'))}

    def update_status(self):
        info = releases.status(self.vault, self.state)
        return {
            'mevcut': self.version(),
            'durum': _text(info.get('status')),
            'hedef': _text(info.get('latest_version')),
            'kontrol_zamani': _text(info.get('checked_at')),
            'yarim_islem': bool(releases.pending_transaction(self.state)),
        }

    def _local_package(self, raw_path):
        text = _line(raw_path, 500)
        if not text:
            raise WebError(400, 'Yerel paket (.zip) yolu gerekli')
        path = Path(text).expanduser().resolve()
        if path.suffix.lower() != '.zip' or not path.is_file():
            raise WebError(400, 'Geçerli bir .zip paket dosyası bulunamadı')
        return path

    def update_check(self, data):
        source = _line(data.get('kaynak'), 20) or 'github'
        if source not in ('github', 'yerel'):
            raise WebError(400, 'Geçersiz güncelleme kaynağı')
        if source == 'yerel':
            package = self._local_package(data.get('paket'))
            import serobeyinn_v3_update as updater
            try:
                res = updater.update(self.vault, self.state, package=package, check=True)
            except Exception as exc:
                raise WebError(400, str(exc)[:300])
            return {'durum': _text(res.get('status')), 'mevcut': _text(res.get('current_version')) or self.version(),
                    'hedef': _text(res.get('version')), 'kaynak': 'yerel'}
        try:
            res = releases.check(self.vault, self.state)
        except Exception as exc:
            raise WebError(502, 'GitHub kontrolü tamamlanamadı: ' + str(exc)[:260])
        return {'durum': _text(res.get('status')), 'mevcut': _text(res.get('current_version')) or self.version(),
                'hedef': _text(res.get('version')), 'kaynak': 'github'}

    def update_apply(self, data):
        if data.get('onay') is not True:
            raise WebError(400, 'Güncelleme için açık onay gerekli')
        source = _line(data.get('kaynak'), 20) or 'github'
        if source not in ('github', 'yerel'):
            raise WebError(400, 'Geçersiz güncelleme kaynağı')
        package = self._local_package(data.get('paket')) if source == 'yerel' else None
        import serobeyinn_v3_update as updater
        try:
            res = updater.update(self.vault, self.state, package=package, check=False)
        except Exception as exc:
            raise WebError(400, 'Güncelleme uygulanamadı: ' + str(exc)[:300])
        return {'durum': _text(res.get('status')), 'surum': _text(res.get('version')) or self.version(),
                'kaynak': source}

    def _prefs_path(self):
        return self.state / 'web' / 'ui-prefs.json'

    def web_title(self):
        try:
            data = json.loads(self._prefs_path().read_text(encoding='utf-8'))
        except (OSError, ValueError):
            return 'SeroBeyinn Web'
        title = _text(data.get('baslik')) if isinstance(data, dict) else None
        return title.strip()[:60] if title and title.strip() else 'SeroBeyinn Web'

    def set_web_title(self, data):
        title = _line(data.get('baslik'), 60) or 'SeroBeyinn Web'
        directory = self.state / 'web'
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        handle, tmp_name = tempfile.mkstemp(prefix='prefs-', suffix='.json', dir=directory)
        try:
            with os.fdopen(handle, 'w', encoding='utf-8') as stream:
                json.dump({'baslik': title}, stream, ensure_ascii=False)
            if os.name != 'nt':
                os.chmod(tmp_name, 0o600)
            os.replace(tmp_name, self._prefs_path())
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise
        return {'baslik': title}

    # --- NAS yedekleme ---------------------------------------------------
    def _backup_path(self):
        return self.state / 'web' / 'nas-backup.json'

    def _backup_read(self):
        try:
            raw = json.loads(self._backup_path().read_text(encoding='utf-8'))
        except (OSError, ValueError):
            raw = {}
        if not isinstance(raw, dict):
            raw = {}
        try:
            cfg = _nas_validate_config(raw.get('ayarlar'))
        except WebError:
            cfg = dict(NAS_DEFAULT_CONFIG)
        history = raw.get('gecmis') if isinstance(raw.get('gecmis'), list) else []
        snapshots = raw.get('snapshotlar') if isinstance(raw.get('snapshotlar'), list) else []
        snapshots = [s for s in snapshots if isinstance(s, str) and NAS_SNAPSHOT_RE.match(s)]
        latest = raw.get('latest') if isinstance(raw.get('latest'), str) and NAS_SNAPSHOT_RE.match(raw.get('latest')) else None
        disk = raw.get('disk') if isinstance(raw.get('disk'), dict) else None
        son = raw.get('son_yedek') if isinstance(raw.get('son_yedek'), dict) else None
        return {
            'ayarlar': cfg,
            'son_yedek': son,
            'gecmis': [row for row in history if isinstance(row, dict)][:NAS_HISTORY_LIMIT],
            'snapshotlar': snapshots,
            'latest': latest,
            'disk': disk,
        }

    def _backup_write(self, record):
        directory = self.state / 'web'
        directory.mkdir(parents=True, exist_ok=True, mode=0o700)
        handle, tmp_name = tempfile.mkstemp(prefix='nas-backup-', suffix='.json', dir=directory)
        try:
            with os.fdopen(handle, 'w', encoding='utf-8') as stream:
                json.dump(record, stream, ensure_ascii=False, indent=2)
            if os.name != 'nt':
                os.chmod(tmp_name, 0o600)
            os.replace(tmp_name, self._backup_path())
        except Exception:
            try:
                os.unlink(tmp_name)
            except OSError:
                pass
            raise

    def backup_status(self):
        saved = self._backup_read()
        cfg = saved['ayarlar']
        key = _nas_expand_key(cfg.get('anahtar_yolu', ''))
        with self._backup_lock:
            job = dict(self._backup_job)
        return {
            'ayarlar': cfg,
            'kasa_yolu': str(self.vault),
            'anahtar_var': bool(key and Path(key).is_file()),
            'araclar': {
                'ssh': bool(shutil.which('ssh')),
                'rsync': bool(_nas_find_local_rsync()),
            },
            'islem': job,
            'son_yedek': saved['son_yedek'],
            'gecmis': saved['gecmis'],
            'snapshotlar': saved['snapshotlar'],
            'latest': saved['latest'],
            'disk': saved['disk'],
            'haric_tutulanlar': list(NAS_EXCLUDES),
        }

    def backup_save_config(self, data):
        with self._backup_lock:
            if self._backup_job.get('calisiyor'):
                raise WebError(409, 'Yedekleme sürerken ayarlar değiştirilemez')
        saved = self._backup_read()
        cfg = _nas_validate_config(data, existing=saved['ayarlar'])
        saved['ayarlar'] = cfg
        self._backup_write(saved)
        return self.backup_status()

    def _nas_probe(self, cfg):
        qdest = shlex.quote(cfg['hedef_yol'])
        script = (
            'set -e\n'
            'RSYNC_BIN=$(command -v rsync 2>/dev/null || true)\n'
            'if [ -z "$RSYNC_BIN" ]; then\n'
            '  for p in /usr/bin/rsync /usr/local/bin/rsync /opt/bin/rsync; do\n'
            '    if [ -x "$p" ]; then RSYNC_BIN="$p"; break; fi\n'
            '  done\n'
            'fi\n'
            'if [ -z "$RSYNC_BIN" ]; then echo "NO_RSYNC"; exit 42; fi\n'
            'echo "RSYNC=$RSYNC_BIN"\n'
            f'DEST={qdest}\n'
            'if [ ! -d "$DEST" ]; then mkdir -p "$DEST" 2>/dev/null || { echo "NO_DIR"; exit 43; }; fi\n'
            'if [ ! -w "$DEST" ]; then echo "NO_WRITE"; exit 44; fi\n'
            'echo "WRITE=OK"\n'
            'LATEST=""\n'
            'if [ -L "$DEST/latest" ]; then\n'
            '  TARGET=$(readlink "$DEST/latest" 2>/dev/null || true)\n'
            '  LATEST=$(basename "$TARGET" 2>/dev/null || true)\n'
            'fi\n'
            'echo "LATEST=$LATEST"\n'
            'if [ -d "$DEST/snapshots" ]; then\n'
            '  ls -1r "$DEST/snapshots" 2>/dev/null | head -n 100 | while IFS= read -r s; do echo "SNAP=$s"; done\n'
            'fi\n'
            'DISK=$(df -Pk "$DEST" 2>/dev/null | awk \'NR==2 {print $2 ":" $4}\')\n'
            'echo "DISK=$DISK"\n'
        )
        result = _nas_run_ssh(cfg, script, timeout=20)
        if result.returncode != 0:
            raise WebError(502, _nas_ssh_error_message(result, cfg))
        info = _nas_parse_probe(result.stdout)
        if not info['rsync']:
            raise WebError(502, 'NAS üzerinde rsync bulunamadı')
        if not info['yazma']:
            raise WebError(502, f"NAS hedef klasörüne yazılamıyor: {cfg['hedef_yol']}")
        return info

    def backup_test(self, data=None):
        saved = self._backup_read()
        cfg = _nas_validate_config(data, existing=saved['ayarlar']) if isinstance(data, dict) and data else saved['ayarlar']
        if not _nas_find_local_rsync():
            raise WebError(400, 'Bu makinede rsync komutu bulunamadı')
        info = self._nas_probe(cfg)
        disk = None
        if info['disk_toplam_kb'] is not None and info['disk_bos_kb'] is not None:
            disk = {'toplam_kb': info['disk_toplam_kb'], 'bos_kb': info['disk_bos_kb']}
        saved['snapshotlar'] = info['snapshotlar']
        saved['latest'] = info['latest']
        saved['disk'] = disk
        self._backup_write(saved)
        return {
            'durum': 'tamam',
            'mesaj': f"Bağlantı başarılı: {cfg['kullanici']}@{cfg['host']}:{cfg['hedef_yol']}",
            'uzak_rsync': info['rsync'],
            'snapshotlar': info['snapshotlar'],
            'latest': info['latest'],
            'disk': disk,
        }

    def backup_start(self, data=None):
        saved = self._backup_read()
        cfg = _nas_validate_config(data, existing=saved['ayarlar']) if isinstance(data, dict) and data else saved['ayarlar']
        if not shutil.which('ssh'):
            raise WebError(400, 'Bu makinede ssh komutu bulunamadı')
        if not _nas_find_local_rsync():
            raise WebError(400, 'Bu makinede rsync komutu bulunamadı')
        # Validate SSH key existence up front before spawning background worker.
        _nas_ssh_opts(cfg)
        stamp = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        started = _nas_now_iso()
        with self._backup_lock:
            if self._backup_job.get('calisiyor'):
                raise WebError(409, 'Bir yedekleme zaten çalışıyor')
            self._backup_job = {
                'calisiyor': True,
                'asama': 'hazirlik',
                'mesaj': 'NAS bağlantısı ve önceki snapshot kontrol ediliyor…',
                'baslangic': started,
                'bitis': None,
                'snapshot': stamp,
            }
            thread = threading.Thread(target=self._backup_worker, args=(cfg, stamp, started), daemon=True)
            self._backup_thread = thread
            thread.start()
            return {'durum': 'baslatildi', 'islem': dict(self._backup_job)}

    def _set_backup_job(self, **fields):
        with self._backup_lock:
            self._backup_job.update(fields)

    def _backup_worker(self, cfg, stamp, started_iso):
        t0 = time.monotonic()
        dest = cfg['hedef_yol']
        in_progress = f'{dest}/.in-progress-{stamp}'
        qdest = shlex.quote(dest)
        qtmp = shlex.quote(in_progress)
        qstamp = shlex.quote(stamp)
        outcome = {
            'durum': 'hata',
            'snapshot': stamp,
            'baslangic': started_iso,
            'bitis': None,
            'sure_sn': 0.0,
            'toplam_dosya': None,
            'aktarilan_dosya': None,
            'toplam_bayt': None,
            'aktarilan_bayt': None,
            'temizlenen': 0,
            'mesaj': '',
            'hata': '',
        }
        snapshots = None
        latest = None
        disk = None
        try:
            probe = self._nas_probe(cfg)
            remote_rsync = probe['rsync']
            prev = probe['latest'] if probe['latest'] and probe['latest'] in probe['snapshotlar'] else None
            prep_script = f'set -e\nmkdir -p {qdest}/snapshots {qtmp}\n'
            prep = _nas_run_ssh(cfg, prep_script, timeout=20)
            if prep.returncode != 0:
                raise WebError(502, _nas_ssh_error_message(prep, cfg))

            self._set_backup_job(
                asama='aktarim',
                mesaj='Dosyalar NAS\'a aktarılıyor (değişmeyenler hardlink ile korunur)…' if prev
                      else 'İlk tam yedek NAS\'a aktarılıyor…',
            )
            rsync_bin = _nas_find_local_rsync()
            ssh_bin = shutil.which('ssh')
            ssh_cmd = shlex.join([ssh_bin, *_nas_ssh_opts(cfg)])
            cmd = [rsync_bin, '-aH', '--delete', '--stats']
            if remote_rsync and remote_rsync != '/usr/bin/rsync':
                cmd.append('--rsync-path=' + remote_rsync)
            for pattern in NAS_EXCLUDES:
                cmd.append('--exclude=' + pattern)
            if prev and NAS_SNAPSHOT_RE.match(prev):
                cmd.append(f'--link-dest={dest}/snapshots/{prev}')
            cmd.extend(['-e', ssh_cmd, str(self.vault) + '/', f"{cfg['kullanici']}@{cfg['host']}:{shlex.quote(in_progress)}/"])
            try:
                res = subprocess.run(cmd, capture_output=True, text=True, timeout=1800, stdin=subprocess.DEVNULL)
            except subprocess.TimeoutExpired:
                raise WebError(504, 'rsync aktarımı zaman aşımına uğradı')
            except OSError as exc:
                raise WebError(500, 'rsync çalıştırılamadı: ' + str(exc)[:200])
            # Exit code 24 = "vanished source files" (benign when temp files disappear during backup)
            if res.returncode not in (0, 24):
                detail = (res.stderr or res.stdout or '').strip().splitlines()
                tail = detail[-1][:240] if detail else f'çıkış kodu {res.returncode}'
                raise WebError(502, f'rsync hatası: {tail}')

            stats = _nas_parse_rsync_stats(res.stdout)
            outcome.update(stats)

            self._set_backup_job(asama='tamamlama', mesaj='Snapshot sabitleniyor ve eski kayıtlar kontrol ediliyor…')
            fin_script = (
                'set -e\n'
                f'DEST={qdest}\n'
                f'STAMP={qstamp}\n'
                f'mv {qtmp} "$DEST/snapshots/$STAMP"\n'
                'ln -sfn "snapshots/$STAMP" "$DEST/latest"\n'
                'ls -1r "$DEST/snapshots" 2>/dev/null | head -n 400 | while IFS= read -r s; do echo "SNAP=$s"; done\n'
                'DISK=$(df -Pk "$DEST" 2>/dev/null | awk \'NR==2 {print $2 ":" $4}\')\n'
                'echo "DISK=$DISK"\n'
            )
            fin = _nas_run_ssh(cfg, fin_script, timeout=30)
            if fin.returncode != 0:
                raise WebError(502, _nas_ssh_error_message(fin, cfg))
            fin_info = _nas_parse_probe(fin.stdout)
            snapshots = fin_info['snapshotlar']
            if stamp not in snapshots:
                snapshots = [stamp] + snapshots
            latest = stamp
            if fin_info['disk_toplam_kb'] is not None and fin_info['disk_bos_kb'] is not None:
                disk = {'toplam_kb': fin_info['disk_toplam_kb'], 'bos_kb': fin_info['disk_bos_kb']}

            keep = cfg.get('saklama', 30)
            pruned = 0
            if keep > 0 and len(snapshots) > keep:
                to_drop = [s for s in snapshots[keep:] if s != stamp and NAS_SNAPSHOT_RE.match(s)]
                if to_drop:
                    drop_cmds = ' && '.join(
                        f'rm -rf -- {shlex.quote(dest + "/snapshots/" + s)}' for s in to_drop
                    )
                    pr = _nas_run_ssh(cfg, drop_cmds, timeout=60)
                    if pr.returncode == 0:
                        pruned = len(to_drop)
                        snapshots = [s for s in snapshots if s not in set(to_drop)]
            outcome['temizlenen'] = pruned
            outcome['durum'] = 'basarili'
            outcome['mesaj'] = f"Yedek tamamlandı: {stamp}" + (f' ({pruned} eski yedek temizlendi)' if pruned else '')
        except Exception as exc:
            msg = exc.message if isinstance(exc, WebError) else f'{type(exc).__name__}: {exc}'
            outcome['hata'] = msg[:300]
            outcome['mesaj'] = 'Yedekleme başarısız: ' + msg[:240]
            try:
                _nas_run_ssh(cfg, f'rm -rf -- {qtmp}', timeout=15)
            except Exception:
                pass
        finally:
            finished_iso = _nas_now_iso()
            outcome['bitis'] = finished_iso
            outcome['sure_sn'] = round(time.monotonic() - t0, 1)
            try:
                saved = self._backup_read()
                saved['son_yedek'] = outcome
                saved['gecmis'] = ([outcome] + saved['gecmis'])[:NAS_HISTORY_LIMIT]
                if snapshots is not None:
                    saved['snapshotlar'] = snapshots
                if latest is not None:
                    saved['latest'] = latest
                if disk is not None:
                    saved['disk'] = disk
                self._backup_write(saved)
            except Exception:
                pass
            self._set_backup_job(
                calisiyor=False,
                asama='tamam' if outcome['durum'] == 'basarili' else 'hata',
                mesaj=outcome['mesaj'],
                bitis=finished_iso,
            )


class WebServer(HTTPServer):
    # SO_REUSEADDR lets a second Windows listener bind a port that is already in use.
    allow_reuse_address = os.name != 'nt'

    def __init__(self, port, core, read_only=False, token=None):
        self.core = core
        self.read_only = bool(read_only)
        self.token = token or secrets.token_urlsafe(32)
        self.launch_token = secrets.token_urlsafe(32)
        self.sessions = {}
        self.last_activity = time.monotonic()
        super().__init__((HOST, port), Handler)
        self.port = self.server_address[1]

    def server_bind(self):
        # HTTPServer.server_bind asks getfqdn(), a DNS lookup that can stall startup.
        socketserver.TCPServer.server_bind(self)
        self.server_name, self.server_port = HOST, self.server_address[1]

    def touch(self):
        self.last_activity = time.monotonic()

    def idle_expired(self, now=None):
        return ((time.monotonic() if now is None else now) - self.last_activity) > IDLE_SECONDS

    def new_session(self):
        while len(self.sessions) >= MAX_SESSIONS:
            self.sessions.pop(next(iter(self.sessions)))
        cookie, csrf = secrets.token_urlsafe(32), secrets.token_urlsafe(32)
        self.sessions[cookie] = csrf
        return cookie

    def new_launch_token(self):
        self.launch_token = secrets.token_urlsafe(32)
        return self.launch_token

    def stop_soon(self):
        threading.Thread(target=self.shutdown, daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    server_version = 'SeroBeyinnWeb'
    sys_version = ''

    def setup(self):
        super().setup()
        self.connection.settimeout(10)

    def handle(self):
        try:
            super().handle()
        except (ConnectionError, TimeoutError, socket.timeout):
            pass

    def log_message(self, format, *args):
        pass  # a request line can carry the launch token

    def end_headers(self):
        for name, value in SECURITY_HEADERS:
            self.send_header(name, value)
        super().end_headers()

    # --- responses -------------------------------------------------------
    def _send(self, status, body, content_type='application/json; charset=utf-8', headers=()):
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        for name, value in headers:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status, data):
        self._send(status, json.dumps(data, ensure_ascii=False).encode('utf-8'))

    def _fail(self, status, message):
        self._json(status, {'hata': status, 'mesaj': message})

    # --- request checks --------------------------------------------------
    def _authorities(self):
        return {f'127.0.0.1:{self.server.port}', f'localhost:{self.server.port}'}

    def _guard(self):
        """Host, Origin and Sec-Fetch-Site must all name this listener; checked before anything else."""
        hosts = self.headers.get_all('Host') or []
        if len(hosts) != 1 or hosts[0].strip().lower() not in self._authorities():
            self._fail(403, 'Bu sunucu yalnız kendi yerel adresinden kullanılabilir')
            return False
        origin = self.headers.get('Origin')
        if origin is not None and origin.strip().lower() not in {'http://' + a for a in self._authorities()}:
            self._fail(403, 'Başka bir siteden gelen istek reddedildi')
            return False
        site = self.headers.get('Sec-Fetch-Site')
        if site is not None and site.strip().lower() not in ('same-origin', 'none'):
            self._fail(403, 'Başka bir siteden gelen istek reddedildi')
            return False
        return True

    def _session(self):
        name = f'serobeyinn_web_{self.server.port}'
        for header in self.headers.get_all('Cookie') or []:
            for part in header.split(';'):
                key, _, value = part.strip().partition('=')
                if key == name and value:
                    for known in list(self.server.sessions):
                        if hmac.compare_digest(known.encode(), value.encode()):
                            return known
        return None

    def _runtime_changed(self):
        """Never serve the CLI and engine of one version against another version's files."""
        if not self.server.core.runtime_changed():
            return False
        self._fail(409, 'SeroBeyinn güncellendi ya da geri alındı; web görünümü kapanıyor. '
                        'İşlem yarım kaldıysa serobeyinn.py recover çalıştırın. Yeniden açmak için: serobeyinn.py web ac')
        self.server.stop_soon()
        return True

    def _bearer(self):
        value = self.headers.get('Authorization', '')
        return value.startswith('Bearer ') and hmac.compare_digest(value[7:].encode(), self.server.token.encode())

    def _read_body(self):
        """A bounded body, read before any rejection: a Windows socket closed with unread bytes resets."""
        length = self.headers.get('Content-Length')
        if self.headers.get('Transfer-Encoding') or length is None or not length.isdecimal():
            self.close_connection = True
            self._fail(411 if length is None else 400, 'Geçersiz istek gövdesi')
            return None
        if int(length) > MAX_BODY:
            self.close_connection = True
            self._fail(413, 'İstek gövdesi çok büyük')
            return None
        body = self.rfile.read(int(length)) if int(length) else b''
        if len(body) != int(length):
            self.close_connection = True
            self._fail(400, 'Eksik istek gövdesi')
            return None
        return body

    # --- GET -------------------------------------------------------------
    def do_GET(self):
        if not self._guard():
            return
        url = urllib.parse.urlsplit(self.path)
        if url.path in STATIC:
            content_type, text = STATIC[url.path]
            self._send(200, text.encode('utf-8'), content_type)
            return
        if url.path == '/':
            self._page(urllib.parse.parse_qs(url.query).get('token', [''])[0])
            return
        if not url.path.startswith('/api/'):
            self._fail(404, 'Bulunamadı')
            return
        session = self._session()
        if not (session or self._bearer()):
            self._fail(401, 'Oturum yok; serobeyinn.py web ac ile yeniden aç')
            return
        if self._runtime_changed():
            return
        if session:  # `web durum` from a terminal is not use of the page
            self.server.touch()
        core, query = self.server.core, urllib.parse.parse_qs(url.query)
        routes = {
            '/api/durum': lambda: {'surum': core.version(), 'kasa': core.vault.name, 'baslik': core.web_title(),
                                   'salt_okunur': self.server.read_only, 'bosta_kapanma_dk': IDLE_SECONDS // 60},
            '/api/doktor': core.doctor,
            '/api/gorevler': core.tasks,
            '/api/ara': lambda: core.search(query.get('q', [''])[0]),
            '/api/kayit': lambda: core.record(query.get('id', [''])[0]),
            '/api/makbuzlar': core.receipts,
            '/api/hafiza': core.memory,
            '/api/graf': lambda: _graph(core),
            '/api/not': lambda: _note(core, query.get('yol', [''])[0]),
            '/api/gozden-gecir': core.review,
            '/api/guncelleme': core.update_status,
            '/api/yedek': core.backup_status,
            '/api/seromem/status': seromem_status,
            '/api/seromem/observations': lambda: _seromem_list('/api/observations', query),
            '/api/seromem/summaries': lambda: _seromem_list('/api/summaries', query),
            '/api/seromem/search': lambda: seromem_search(query),
            '/api/seromem/aktarimlar': lambda: seromem_ledger(core),
        }
        self._route(routes.get(url.path))

    def _page(self, token):
        if token:
            launch = self.server.launch_token
            if not launch or not hmac.compare_digest(token.encode(), launch.encode()):
                self._send(401, ui.unlock_page(True).encode('utf-8'), 'text/html; charset=utf-8')
                return
            self.server.launch_token = None
            cookie = self.server.new_session()
            self.server.touch()
            # The token leaves the address bar at once; the session lives only in the HttpOnly cookie.
            self._send(303, b'', 'text/plain; charset=utf-8', (
                ('Set-Cookie', f'serobeyinn_web_{self.server.port}={cookie}; HttpOnly; SameSite=Strict; Path=/'),
                ('Location', '/')))
            return
        session = self._session()
        if not session:
            self._send(401, ui.unlock_page(False).encode('utf-8'), 'text/html; charset=utf-8')
            return
        self.server.touch()
        page = ui.index_page(self.server.sessions[session], self.server.read_only)
        self._send(200, page.encode('utf-8'), 'text/html; charset=utf-8')

    def _route(self, handler, *arguments):
        if handler is None:
            self._fail(404, 'Bulunamadı')
            return
        try:
            self._json(200, handler(*arguments))
        except WebError as exc:
            self._fail(exc.status, exc.message)
        except Exception as exc:  # the page shows a short reason; nothing else leaves the process
            self._fail(500, (type(exc).__name__ + ': ' + str(exc))[:300])

    # --- POST ------------------------------------------------------------
    def do_POST(self):
        body = self._read_body()
        if body is None or not self._guard():
            return
        path = urllib.parse.urlsplit(self.path).path
        if self._bearer() and self.headers.get('Origin') is None:
            if path == '/api/kapat':
                self._json(200, {'durum': 'kapaniyor'})
                self.server.stop_soon()
                return
            if path == '/api/ac':
                self._json(200, {'token': self.server.new_launch_token()})
                return
        session = self._session()
        if not session:
            self._fail(401, 'Oturum yok; serobeyinn.py web ac ile yeniden aç')
            return
        if self.headers.get('Origin') is None:
            self._fail(403, 'Yazma isteği kaynak (Origin) başlığı taşımalı')
            return
        if self.headers.get('Content-Type', '').split(';')[0].strip().lower() != 'application/json':
            self._fail(415, 'Yazma isteği JSON olmalı')
            return
        if not hmac.compare_digest(self.headers.get('X-SeroBeyinn-CSRF', '').encode(), self.server.sessions[session].encode()):
            self._fail(403, 'CSRF belirteci geçersiz; sayfayı yenile')
            return
        try:
            data = json.loads(body.decode('utf-8') or '{}')
        except (UnicodeDecodeError, ValueError):
            data = None
        if not isinstance(data, dict):
            self._fail(400, 'İstek gövdesi bir JSON nesnesi olmalı')
            return
        self.server.touch()
        if path == '/api/etkinlik':
            self._json(200, {'durum': 'tamam'})
            return
        if path == '/api/kapat':
            self._json(200, {'durum': 'kapaniyor'})
            self.server.stop_soon()
            return
        if self._runtime_changed():
            return
        core = self.server.core
        routes = {'/api/gorev': core.create_task, '/api/gorev/durum': core.set_status,
                  '/api/esitle': lambda _: core.sync(), '/api/hafiza/sikistir': lambda _: core.compact(),
                  '/api/ayarlar': core.set_web_title, '/api/guncelleme/kontrol': core.update_check,
                  '/api/guncelleme/uygula': core.update_apply,
                  '/api/yedek/ayarlar': core.backup_save_config,
                  '/api/yedek/test': core.backup_test,
                  '/api/yedek/baslat': core.backup_start,
                  '/api/seromem/export-to-vault': lambda d: seromem_export(core, d),
                  '/api/seromem/sil': lambda d: seromem_delete(core, d),
                  '/api/seromem/gizle': lambda d: seromem_hide(core, d),
                  '/api/seromem/gizle-geri': lambda d: seromem_unhide(core, d),
                  '/api/seromem/push-to-mem': lambda d: seromem_push(core, d)}
        if path in routes and self.server.read_only:
            self._fail(403, 'Sunucu salt okunur modda; yazma kapalı')
            return
        self._route(routes.get(path), data)


# --- lifecycle --------------------------------------------------------------
def _running_path(state):
    return Path(state) / 'web' / RUNNING


def read_running(state):
    try:
        data = json.loads(_running_path(state).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None
    if (not isinstance(data, dict) or type(data.get('port')) is not int or not isinstance(data.get('token'), str)
            or not 0 < data['port'] < 65536):
        return None
    return data


def write_running(state, server):
    path = _running_path(state)
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    data = {'schema': 1, 'port': server.port, 'pid': os.getpid(), 'token': server.token,
            'read_only': server.read_only, 'started_at': int(time.time())}
    handle, temporary = tempfile.mkstemp(prefix='.running-', dir=path.parent)
    try:
        with os.fdopen(handle, 'w', encoding='utf-8') as stream:
            json.dump(data, stream)
        os.chmod(temporary, 0o600)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def clear_running(state, token=None):
    """Remove the record; with a token, only when it still names that server."""
    current = read_running(state)
    if token is not None and (current is None or not hmac.compare_digest(current['token'].encode(), token.encode())):
        return
    try:
        _running_path(state).unlink()
    except OSError:
        pass


def _request(running, method, path, timeout=2.0):
    connection = http.client.HTTPConnection(HOST, running['port'], timeout=timeout)
    try:
        headers = {'Host': f"127.0.0.1:{running['port']}", 'Authorization': 'Bearer ' + running['token']}
        if method == 'POST':
            headers.update({'Content-Type': 'application/json', 'Content-Length': '2'})
        connection.request(method, path, body=b'{}' if method == 'POST' else None, headers=headers)
        response = connection.getresponse()
        return response.status, response.read()
    finally:
        connection.close()


def alive(running):
    try:
        status, _ = _request(running, 'GET', '/api/durum')
        return status == 200
    except (OSError, http.client.HTTPException):
        return False


def launch_url(running):
    status, body = _request(running, 'POST', '/api/ac')
    if status != 200:
        raise WebError(status, 'Web görünümü için yeni açılış bağlantısı alınamadı')
    try:
        token = json.loads(body).get('token')
    except (ValueError, TypeError):
        token = None
    if not isinstance(token, str) or not token:
        raise WebError(502, 'Web görünümü geçersiz açılış bağlantısı döndürdü')
    return f"http://127.0.0.1:{running['port']}/?token={token}"


def bind(core, port=None, read_only=False):
    candidates = (port,) if port else PORTS + (0,)
    last = None
    for candidate in candidates:
        try:
            return WebServer(candidate, core, read_only=read_only)
        except OSError as exc:
            last = exc
    raise WebError(409, f'Port kullanılamıyor: {port}' if port else 'Boş port bulunamadı') from last


def _manual_launch_help():
    return ('Yeni oturum için ayrı bir terminalde serobeyinn.py web ac --no-browser --json çalıştırın. '
            'JSON adres alanı tek kullanımlık giriş bağlantısı içerir; paylaşmayın veya kaydetmeyin.')


def serve(core, port=None, read_only=False, open_browser=True, as_json=False):
    running = read_running(core.state)
    if running and alive(running):
        url = launch_url(running)
        # Don't expose launch token in human output (#691.1)
        display_url = f'http://127.0.0.1:{running["port"]}/'
        _say(as_json, {'durum': 'zaten_calisiyor', 'adres': url, 'salt_okunur': bool(running.get('read_only'))},
             'Web görünümü zaten çalışıyor: ' + display_url + ('' if open_browser else '\n' + _manual_launch_help()))
        if open_browser:
            webbrowser.open(url)
        return 0
    server = bind(core, port, read_only)
    try:
        write_running(core.state, server)
        url = f'http://127.0.0.1:{server.port}/?token={server.launch_token}'
        # Don't expose launch token in human output (#691.1); it's single-use and consumed on first browser visit
        display_url = f'http://127.0.0.1:{server.port}/'
        _say(as_json, {'durum': 'basladi', 'adres': url, 'salt_okunur': server.read_only},
             '\n'.join(('SeroBeyinn web görünümü açıldı (yalnız bu bilgisayar).',
                         ('Tarayıcıda açılıyor: ' + display_url + ' (tek kullanımlık bağlantı, terminallerde gösterilmiyor)'
                          if open_browser else 'Tarayıcı açılmadı: ' + display_url + '\n' + _manual_launch_help()),
                         'Mod: ' + ('salt okunur' if server.read_only else 'yazma açık (görev, eşitleme, sıkıştırma)'),
                         f'{IDLE_SECONDS // 60} dakika kullanılmazsa kapanır. Kapatmak için Ctrl+C ya da serobeyinn.py web durdur.')))
    except BaseException:
        # A server that never got announced never serves: no open port, no stale running record.
        server.server_close()
        clear_running(core.state, server.token)
        raise
    if open_browser:
        webbrowser.open(url)

    def watchdog():
        while not stopped.wait(15):
            if server.idle_expired():
                server.shutdown()
                return
    stopped = threading.Event()
    threading.Thread(target=watchdog, daemon=True).start()
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        stopped.set()
        server.server_close()
        clear_running(core.state, server.token)
    if not as_json:
        _say(False, None, 'Web görünümü kapandı.')
    return 0


def status(state):
    running = read_running(state)
    if running and alive(running):
        return {'durum': 'calisiyor', 'adres': f"http://127.0.0.1:{running['port']}/", 'port': running['port'],
                'salt_okunur': bool(running.get('read_only'))}
    return {'durum': 'calismiyor', 'eski_kayit': running is not None}


def stop(state):
    running = read_running(state)
    if not running:
        return {'durum': 'calismiyor'}
    if alive(running):
        try:
            _request(running, 'POST', '/api/kapat')
        except (OSError, http.client.HTTPException):
            pass
        deadline = time.monotonic() + 5
        while alive(running) and time.monotonic() < deadline:
            time.sleep(0.1)
        if alive(running):
            return {'durum': 'durdurulamadi', 'port': running['port']}
        clear_running(state, running['token'])
        return {'durum': 'durduruldu', 'port': running['port']}
    clear_running(state, running['token'])
    return {'durum': 'calismiyor', 'eski_kayit_temizlendi': True}


def _human(result):
    state = result['durum']
    if state == 'calisiyor':
        return 'Web görünümü çalışıyor: ' + result['adres'] + (' (salt okunur)' if result.get('salt_okunur') else '')
    if state == 'durduruldu':
        return 'Web görünümü durduruldu.'
    if state == 'durdurulamadi':
        return 'Web görünümü durdurulamadı (port ' + str(result['port']) + '); terminalindeki sunucuyu Ctrl+C ile kapat.'
    return 'Web görünümü çalışmıyor.' + (' Eski çalışma kaydı temizlendi.' if result.get('eski_kayit_temizlendi') else '')


def _say(as_json, data, text):
    # JSON stays ASCII, as the CLI's own, so it reads the same under any code page; text for a
    # person relies on main() having set errors='replace' on stdout.
    print(json.dumps(data, ensure_ascii=True) if as_json else text, flush=True)


def _replace_unprintable(stream):
    """A piped or redirected Windows stdout writes the ANSI code page, and cp1252 has no ı or ş:
    a character it cannot show prints as '?' instead of failing the command (as serobeyinn.py, #268)."""
    if hasattr(stream, 'reconfigure'):
        stream.reconfigure(errors='replace')


def _state_for(vault, cli):
    """The state root serobeyinn.py itself would use for this vault."""
    try:
        raw = json.loads((vault / '.serobeyinn-runtime.json').read_text(encoding='utf-8')).get('state')
    except (OSError, ValueError, AttributeError):
        raw = None
    if isinstance(raw, str) and raw and Path(raw).expanduser().is_absolute():
        return cli.resolve_state(vault, Path(raw))
    return cli.default_state(vault)


def main(argv=None, vault=None, state=None, cli=None):
    _replace_unprintable(sys.stdout)  # before argparse too: its --help text is Turkish
    parser = argparse.ArgumentParser(prog='serobeyinn.py web', description='İsteğe bağlı yerel web görünümü (yalnız 127.0.0.1)')
    parser.add_argument('--json', action='store_true', help=argparse.SUPPRESS)
    parser.add_argument('--vault', type=Path, help=argparse.SUPPRESS)
    parser.add_argument('--state', type=Path, help=argparse.SUPPRESS)
    sub = parser.add_subparsers(dest='komut')
    start = sub.add_parser('ac', help='Sunucuyu başlat ve tarayıcıda aç')
    start.add_argument('--port', type=int, help='Tercih edilen port (varsayılan 7373-7393 arası ilk boş port)')
    start.add_argument('--read-only', action='store_true', help='Salt okunur: görev, eşitleme ve sıkıştırma kapalı')
    start.add_argument('--no-browser', action='store_true', help='Tarayıcıyı açma; manuel tek kullanımlık giriş bağlantısı için --json ekle')
    sub.add_parser('durum', help='Çalışıyor mu?')
    sub.add_parser('durdur', help='Çalışan sunucuyu kapat')
    args = parser.parse_args(list(sys.argv[1:] if argv is None else argv))
    port = getattr(args, 'port', None)
    if port is not None and not 1024 <= port <= 65535:
        parser.error('--port 1024 ile 65535 arasında olmalı')
    vault = vault or args.vault
    if vault is None or not Path(vault).expanduser().is_dir():
        parser.error('--vault mevcut bir klasör olmalı')
    vault = Path(vault).expanduser().resolve()
    try:
        if (args.komut or 'ac') != 'ac':
            if state is None and args.state is None:
                cli = cli or load_cli()
            state = Path(state or args.state or _state_for(vault, cli)).resolve()
            result = status(state) if args.komut == 'durum' else stop(state)
            _say(args.json, result, _human(result))
            return 0 if result['durum'] != 'durdurulamadi' else 1
        cli = cli or load_cli()
        state = Path(state or args.state or _state_for(vault, cli)).resolve()
        if state == vault or vault in state.parents:
            raise WebError(400, 'state klasörü vault dışında olmalı')
        core = Core(vault, state, cli)
        return serve(core, port=port, read_only=getattr(args, 'read_only', False),
                     open_browser=not getattr(args, 'no_browser', False), as_json=args.json)
    except WebError as exc:
        _say(args.json, {'durum': 'hata', 'mesaj': exc.message}, 'Hata: ' + exc.message)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
