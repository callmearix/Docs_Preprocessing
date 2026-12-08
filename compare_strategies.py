import json
import re
from pathlib import Path

from text_cleaner import clean_text
from chunking import chunk_fixed_size, tokenize_by_sentences, tokenize_by_words


PROJECT_FOLDER = Path(__file__).resolve().parent
INPUT_FILE = PROJECT_FOLDER / "data" / "cleaned_documents.txt"
OUTPUT_FOLDER = PROJECT_FOLDER / "results"

DOCUMENT_ID = 3

STRATEGY_A_CHUNK_SIZE = 3
STRATEGY_A_OVERLAP_SIZE = 1

STRATEGY_B_CHUNK_SIZE = 100
STRATEGY_B_OVERLAP_SIZE = 20

QUESTIONS = [
    {
        "question": "Сколько времени нужно варить мясо для борща?",
        "sentence_index": 0,
    },
    {
        "question": "Как нужно тушить свеклу для борща?",
        "sentence_index": 1,
    },
    {
        "question": "Какие специи добавляют в борщ?",
        "sentence_index": 4,
    },
]


def load_document(file_path, document_id):
    source_text = file_path.read_text(encoding="utf-8")
    headers = list(
        re.finditer(r"(?m)^--- DOCUMENT_(\d+): (.*?) ---\s*$", source_text)
    )

    for index, header in enumerate(headers):
        if int(header.group(1)) == document_id:
            if index + 1 < len(headers):
                document_end = headers[index + 1].start()
            else:
                document_end = len(source_text)

            return source_text[header.end():document_end].strip()

    raise ValueError(f"Документ с ID {document_id} не найден в {file_path}")


def make_chunk_records(chunks, token_unit):
    records = []

    for chunk_index, chunk in enumerate(chunks):
        if token_unit == "sentences":
            token_count = len(tokenize_by_sentences(chunk))
        else:
            token_count = len(tokenize_by_words(chunk))

        records.append(
            {
                "document_id": DOCUMENT_ID,
                "chunk_index": chunk_index,
                "text": chunk,
                "token_count": token_count,
                "token_unit": token_unit,
                "word_count": len(tokenize_by_words(chunk)),
                "char_count": len(chunk),
            }
        )

    return records


def count_sentences_crossing_word_boundaries(sentences, chunk_size, overlap_size):
    sentence_ranges = []
    current_position = 0

    for sentence in sentences:
        sentence_word_count = len(tokenize_by_words(sentence))
        sentence_start = current_position
        sentence_end = sentence_start + sentence_word_count
        sentence_ranges.append((sentence_start, sentence_end))
        current_position = sentence_end

    step = chunk_size - overlap_size
    boundary = chunk_size
    crossed_sentences = set()

    while boundary < current_position:
        for sentence_index, sentence_range in enumerate(sentence_ranges):
            sentence_start, sentence_end = sentence_range
            if sentence_start < boundary < sentence_end:
                crossed_sentences.add(sentence_index)
        boundary += step

    return len(crossed_sentences)


def count_sentences_not_kept_whole(sentences, chunk_texts):
    count = 0

    for sentence in sentences:
        is_whole = any(sentence in chunk for chunk in chunk_texts)
        if not is_whole:
            count += 1

    return count


def count_answer_evidence(sentences, chunk_texts):
    found = 0

    for question in QUESTIONS:
        evidence = sentences[question["sentence_index"]]
        if any(evidence in chunk for chunk in chunk_texts):
            found += 1

    return found


def calculate_metrics(strategy_name, records, sentences, total_word_count, crossed_sentences=0):
    chunk_texts = [record["text"] for record in records]
    chunk_count = len(records)

    if chunk_count:
        average_words = sum(record["word_count"] for record in records) / chunk_count
        average_chars = sum(record["char_count"] for record in records) / chunk_count
    else:
        average_words = 0
        average_chars = 0

    total_chunk_words = sum(record["word_count"] for record in records)
    extra_words = total_chunk_words - total_word_count
    redundancy_percent = extra_words / total_word_count * 100 if total_word_count else 0

    return {
        "strategy": strategy_name,
        "chunk_count": chunk_count,
        "average_words": average_words,
        "average_chars": average_chars,
        "crossed_sentences": crossed_sentences,
        "broken_sentences": count_sentences_not_kept_whole(sentences, chunk_texts),
        "answers_found": count_answer_evidence(sentences, chunk_texts),
        "answer_total": len(QUESTIONS),
        "redundancy_percent": redundancy_percent,
    }


def save_json(file_path, records):
    file_path.parent.mkdir(parents=True, exist_ok=True)
    file_path.write_text(
        json.dumps(records, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def print_metrics_table(metrics):
    headers = [
        "Стратегия",
        "Чанки",
        "Ср. слов",
        "Ср. символов",
        "Границы предложений",
        "Потеряно целых предложений",
        "Ответы",
        "Дублирование",
    ]

    rows = []
    for item in metrics:
        rows.append(
            [
                item["strategy"],
                str(item["chunk_count"]),
                f'{item["average_words"]:.1f}',
                f'{item["average_chars"]:.1f}',
                str(item["crossed_sentences"]),
                str(item["broken_sentences"]),
                f'{item["answers_found"]}/{item["answer_total"]}',
                f'{item["redundancy_percent"]:.1f}%',
            ]
        )

    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]
    header_line = " | ".join(
        headers[index].ljust(widths[index]) for index in range(len(headers))
    )
    separator = "-+-".join("-" * width for width in widths)

    print(header_line)
    print(separator)
    for row in rows:
        print(" | ".join(row[index].ljust(widths[index]) for index in range(len(row))))


def print_question_results(sentences, strategy_a_records, strategy_b_records):
    print("\nПроверка вопросов по документу:")

    for question in QUESTIONS:
        evidence = sentences[question["sentence_index"]]
        strategy_a_chunks = [
            record["chunk_index"]
            for record in strategy_a_records
            if evidence in record["text"]
        ]
        strategy_b_chunks = [
            record["chunk_index"]
            for record in strategy_b_records
            if evidence in record["text"]
        ]

        print(f'Вопрос: {question["question"]}')
        print(f"  Стратегия A, номера чанков: {strategy_a_chunks}")
        print(f"  Стратегия B, номера чанков: {strategy_b_chunks}")


def main():
    raw_document = load_document(INPUT_FILE, DOCUMENT_ID)
    cleaned_document = clean_text(raw_document)

    sentences = tokenize_by_sentences(cleaned_document)
    words = tokenize_by_words(cleaned_document)

    strategy_a_token_chunks = chunk_fixed_size(
        sentences,
        STRATEGY_A_CHUNK_SIZE,
        STRATEGY_A_OVERLAP_SIZE,
    )
    strategy_a_text_chunks = [" ".join(chunk) for chunk in strategy_a_token_chunks]
    strategy_a_records = make_chunk_records(strategy_a_text_chunks, "sentences")

    strategy_b_token_chunks = chunk_fixed_size(
        words,
        STRATEGY_B_CHUNK_SIZE,
        STRATEGY_B_OVERLAP_SIZE,
    )
    strategy_b_text_chunks = [" ".join(chunk) for chunk in strategy_b_token_chunks]
    strategy_b_records = make_chunk_records(strategy_b_text_chunks, "words")

    save_json(OUTPUT_FOLDER / "strategy_A.json", strategy_a_records)
    save_json(OUTPUT_FOLDER / "strategy_B.json", strategy_b_records)

    strategy_a_metrics = calculate_metrics(
        "A: предложения",
        strategy_a_records,
        sentences,
        len(words),
    )
    strategy_b_metrics = calculate_metrics(
        "B: слова",
        strategy_b_records,
        sentences,
        len(words),
        count_sentences_crossing_word_boundaries(
            sentences,
            STRATEGY_B_CHUNK_SIZE,
            STRATEGY_B_OVERLAP_SIZE,
        ),
    )

    print(f"Документ: {DOCUMENT_ID} — очищенный фрагмент рецепта борща")
    print(f"Исходный размер: {len(words)} слов, {len(sentences)} предложений, {len(cleaned_document)} символов")
    print_metrics_table([strategy_a_metrics, strategy_b_metrics])
    print_question_results(sentences, strategy_a_records, strategy_b_records)
    print(f"\nJSON-файлы сохранены в: {OUTPUT_FOLDER}")


if __name__ == "__main__":
    main()
    
