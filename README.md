# quietrag

Search your own .md / .txt notes by asking a question. Everything stays on your computer. No network, no API key.

## Use

```
pip install .            # from this folder (Python 3.11+)
rag index ./sample_docs
rag ask "How long are database backups kept?" --dir ./sample_docs
```

Output: top passages with `file:line` and a short snippet.

## How it works

Keyword ranking (BM25) written with the Python standard library. English words are matched as words; Korean text is matched by character pairs. It does not understand meaning (no embeddings) in this version.

## Limits (v0.1)

- Only .md and .txt, UTF-8. Files in other encodings are skipped and listed by `rag index`.
- Finds passages that share words with your question; it does not write answers.
- Re-run `rag index` after files change.

## Tests

```
python -m unittest discover -s tests
```

## Verified environment

- macOS (Darwin 27.2), Python 3.11.9, fresh venv, `pip install .` — unit test OK, `rag index` + 3 sample questions return the expected file first (2026-12-01).

## License

MIT — see LICENSE.

## quietrag Pro (planned)

Meaning-based search, PDF/DOCX and a local MCP server. Interested? 👍 and subscribe to issue #1.
