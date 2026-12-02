"""quietrag engine: local keyword search (BM25) over md/txt files. Standard library only."""
import json
import math
import re
import unicodedata
from collections import Counter
from pathlib import Path

INDEX_DIR = ".quietrag"
INDEX_FILE = "index.json"
EXTS = {".md", ".txt"}
MAX_CHUNK = 600  # characters

_WORD = re.compile(r"[a-z0-9]+|[가-힣]+")


def tokenize(text):
    """English/number words as-is; Korean runs as character pairs (bigrams)."""
    out = []
    # Korean may be stored as separate letters (NFD); join them so it matches 가-힣.
    for m in _WORD.findall(unicodedata.normalize("NFC", text).lower()):
        if "가" <= m[0] <= "힣":
            if len(m) == 1:
                out.append(m)
            else:
                out.extend(m[i:i + 2] for i in range(len(m) - 1))
        else:
            out.append(m)
    return out


def chunk_file(text):
    """Split into paragraphs, join short ones up to MAX_CHUNK. Returns [(start_line, text)]."""
    chunks, buf, buf_start = [], [], None
    lines = text.splitlines()
    para, para_start = [], None

    def flush_para():
        nonlocal para, para_start, buf, buf_start
        if not para:
            return
        ptext = "\n".join(para).strip()
        if buf and sum(len(x) for x in buf) + len(ptext) > MAX_CHUNK:
            chunks.append((buf_start, "\n".join(buf)))
            buf, buf_start = [], None
        if buf_start is None:
            buf_start = para_start
        buf.append(ptext)
        para, para_start = [], None

    for i, line in enumerate(lines, 1):
        if line.strip() == "":
            flush_para()
        else:
            if para_start is None:
                para_start = i
            para.append(line)
    flush_para()
    if buf:
        chunks.append((buf_start, "\n".join(buf)))
    return chunks


def build_index(folder, skipped=None):
    root = Path(folder).resolve()
    if not root.is_dir():
        raise SystemExit(f"Not a folder: {folder}")
    chunks = []
    files = 0
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in EXTS:
            continue
        if INDEX_DIR in p.relative_to(root).parts:
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            if skipped is not None:
                skipped.append(p.relative_to(root).as_posix())
            continue
        files += 1
        rel = p.relative_to(root).as_posix()
        for start, ctext in chunk_file(text):
            chunks.append({"file": rel, "line": start, "text": ctext})
    out_dir = root / INDEX_DIR
    out_dir.mkdir(exist_ok=True)
    (out_dir / INDEX_FILE).write_text(
        json.dumps({"version": 1, "chunks": chunks}, ensure_ascii=False), encoding="utf-8"
    )
    return files, len(chunks)


def search(folder, question, top=3):
    path = Path(folder).resolve() / INDEX_DIR / INDEX_FILE
    if not path.exists():
        raise SystemExit(f"No index in {folder}. Run: rag index {folder}")
    chunks = json.loads(path.read_text(encoding="utf-8"))["chunks"]
    if not chunks:
        return []
    tfs = [Counter(tokenize(c["text"])) for c in chunks]
    lens = [sum(t.values()) for t in tfs]
    avg = sum(lens) / len(lens) or 1
    n = len(chunks)
    df = Counter()
    for t in tfs:
        df.update(t.keys())
    q = tokenize(question)
    k1, b = 1.5, 0.75
    scored = []
    for c, tf, ln in zip(chunks, tfs, lens):
        s = 0.0
        for term in set(q):
            f = tf.get(term, 0)
            if not f:
                continue
            idf = math.log(1 + (n - df[term] + 0.5) / (df[term] + 0.5))
            s += idf * f * (k1 + 1) / (f + k1 * (1 - b + b * ln / avg))
        if s > 0:
            scored.append((s, c))
    scored.sort(key=lambda x: -x[0])
    return scored[:top]
