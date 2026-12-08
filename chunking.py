import json
import re
from pathlib import Path


CHUNK_SIZE = 40
OVERLAP_SIZE = 8

PROJECT_FOLDER = Path(__file__).resolve().parent / "data"
INPUT_FILE = PROJECT_FOLDER / "cleaned_documents.txt"
OUTPUT_FILE = PROJECT_FOLDER / "chunks.json"


def tokenize_by_sentences(text):
    text = text.strip()
    if not text:
        return []

    sentences = re.split(r"(?<=[.!?])\s+", text)
    return [sentence.strip() for sentence in sentences if sentence.strip()]


def tokenize_by_words(text):
    return text.split()


def chunk_fixed_size(tokens, chunk_size, overlap_size):
    if not isinstance(chunk_size, int) or isinstance(chunk_size, bool) or chunk_size <= 0:
        raise ValueError("chunk_size должен быть положительным целым числом")

    if not isinstance(overlap_size, int) or isinstance(overlap_size, bool):
        raise ValueError("overlap_size должен быть целым числом")

    if overlap_size < 0 or overlap_size >= chunk_size:
        raise ValueError("overlap_size должен быть от 0 до chunk_size - 1")

    if not tokens:
        return []

    chunks = []
    step = chunk_size - overlap_size
    start = 0

    while start < len(tokens):
        chunk = tokens[start:start + chunk_size]
        chunks.append(chunk)

        if start + chunk_size >= len(tokens):
            break

        start += step

    return chunks


def chunk_document(text, tokenizer, chunk_size, overlap_size):
    tokens = tokenizer(text)
    token_chunks = chunk_fixed_size(tokens, chunk_size, overlap_size)
    return [" ".join(chunk) for chunk in token_chunks]


def read_documents(text):
    headers = list(re.finditer(r"(?m)^--- DOCUMENT (\d+) ---\s*$", text))
    documents = []

    for index, header in enumerate(headers):
        if index + 1 < len(headers):
            document_end = headers[index + 1].start()
        else:
            document_end = len(text)

        document_text = text[header.end():document_end].strip()
        documents.append((int(header.group(1)), document_text))

    return documents


def create_chunks():
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Не найден файл с очищенными документами: {INPUT_FILE}"
        )

    source_text = INPUT_FILE.read_text(encoding="utf-8")
    documents = read_documents(source_text)
    result = []

    for document_id, document_text in documents:
        chunks = chunk_document(
            document_text,
            tokenize_by_words,
            CHUNK_SIZE,
            OVERLAP_SIZE
        )

        for chunk_index, chunk in enumerate(chunks):
            result.append(
                {
                    "document_id": document_id,
                    "chunk_index": chunk_index,
                    "text": chunk,
                    "token_count": len(tokenize_by_words(chunk)),
                }
            )

    PROJECT_FOLDER.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"Создано чанков: {len(result)}")
    print(f"Результат сохранён в: {OUTPUT_FILE}")


if __name__ == "__main__":
    create_chunks()
    
