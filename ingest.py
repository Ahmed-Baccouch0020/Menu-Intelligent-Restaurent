import argparse
import hashlib
from pathlib import Path

import pymupdf

from app.knowledge import ensure_index, embed


def page_to_text(page):
    """Texte d'une page, avec les tableaux convertis en lignes 'a | b | c'."""
    tables = page.find_tables().tables
    zones = [pymupdf.Rect(t.bbox) for t in tables]
    parts = []

    for x0, y0, x1, y1, texte, *_ in page.get_text("blocks"):
        if not any(pymupdf.Rect(x0, y0, x1, y1).intersects(z) for z in zones):
            propre = " ".join(texte.split())
            if propre:
                parts.append((y0, propre))

    for t, zone in zip(tables, zones):
        lignes = []
        for row in t.extract():
            cellules = [" ".join((c or "").split()) for c in row]
            cellules = [c for c in cellules if c]
            if cellules:
                lignes.append(" | ".join(cellules))
        if lignes:
            parts.append((zone.y0, "\n".join(lignes)))

    parts.sort(key=lambda p: p[0])
    return "\n".join(p[1] for p in parts)


def chunks(text, size=1100, overlap=300):
    text = '\n'.join(' '.join(l.split()) for l in text.splitlines() if l.strip())
    step = size - overlap
    return [text[i:i + size] for i in range(0, len(text), step) if len(text[i:i + size]) > 80]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--pdf', default='data/Menu Salta Berger.pdf')
    args = parser.parse_args()
    pdf = Path(args.pdf)
    if not pdf.exists():
        raise SystemExit(f'PDF not found: {pdf}')

    index = ensure_index()
    index.delete(delete_all=True)   # vide l'ancien contenu

    with pymupdf.open(pdf) as doc:
        batch = []
        for page_number, page in enumerate(doc, start=1):
            texte = page_to_text(page)
            print(f'--- Page {page_number} ---\n{texte}\n')   # pour vérifier l'extraction
            for part, content in enumerate(chunks(texte), start=1):
                key = hashlib.sha256(f'{pdf.name}:{page_number}:{part}:{content}'.encode()).hexdigest()
                batch.append((key, content, {'page': page_number, 'text': content, 'file': pdf.name}))
                if len(batch) >= 50:
                    vectors = embed([b[1] for b in batch])
                    index.upsert(vectors=[{'id': b[0], 'values': v, 'metadata': b[2]} for b, v in zip(batch, vectors)])
                    batch = []
        if batch:
            vectors = embed([b[1] for b in batch])
            index.upsert(vectors=[{'id': b[0], 'values': v, 'metadata': b[2]} for b, v in zip(batch, vectors)])
    print('Ingestion complete')


if __name__ == '__main__':
    main()