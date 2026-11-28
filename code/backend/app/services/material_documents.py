"""Build page-aware document chunks from already sanitized attachment text."""
from datetime import datetime, timezone
import hashlib
import re

from fastapi import HTTPException


CHUNK_CHARACTERS = 1200
MAX_DOCUMENT_CHARACTERS = 2_000_000
MAX_DOCUMENT_CHUNKS = 10000


def document_chunks(text, is_pdf=False):
    index = 0
    for page, content in enumerate(text.split('\f'), 1):
        for paragraph, match in enumerate(re.finditer(r'\S.*?(?=\n[ \t]*\n|\Z)', content, re.S), 1):
            block = match.group().strip()
            for offset in range(0, len(block), CHUNK_CHARACTERS):
                part = block[offset:offset + CHUNK_CHARACTERS].strip()
                if not part:
                    continue
                yield {
                    'index': index, 'page': page if is_pdf else None,
                    'paragraph': paragraph, 'part': offset // CHUNK_CHARACTERS + 1,
                    'line': content.count('\n', 0, match.start() + offset) + 1,
                    'text': part,
                }
                index += 1


def build_document(file_id, name, text, extension):
    if len(text) > MAX_DOCUMENT_CHARACTERS:
        raise HTTPException(413, '提取正文超过200万字，请分成多个文件上传')
    chunks = []
    for chunk in document_chunks(text, extension == '.pdf'):
        if len(chunks) >= MAX_DOCUMENT_CHUNKS:
            raise HTTPException(413, '资料分段过多，请分成多个文件上传')
        chunks.append(chunk)
    metadata = {
        'id': file_id, 'name': name, 'version': 1, 'type': extension.lstrip('.'),
        'created_at': datetime.now(timezone.utc).isoformat(),
        'characters': len(text), 'chunk_count': len(chunks),
        'page_count': len(text.split('\f')) if extension == '.pdf' else None,
        'status': 'ready' if chunks else 'no_text',
        'content_sha256': hashlib.sha256(text.encode()).hexdigest(),
        'index_status': 'not_indexed',
    }
    return metadata, chunks
