import re
from pathlib import Path

from text_cleaner import clean_text


PROJECT_FOLDER = Path(__file__).resolve().parent
INPUT_FILE = PROJECT_FOLDER / "data" / "sample_documents.txt"
OUTPUT_FILE = PROJECT_FOLDER / "data" / "cleaned_documents.txt"

source_text = INPUT_FILE.read_text(encoding="utf-8")
document_headers = list(
    re.finditer(r"(?m)^--- DOCUMENT_(\d+): (.*?) ---\s*$", source_text)
)

cleaned_documents = []

for index, header in enumerate(document_headers):
    if index + 1 < len(document_headers):
        document_end = document_headers[index + 1].start()
    else:
        document_end = len(source_text)

    document_body = source_text[header.end():document_end]
    document_title = clean_text(header.group(2))
    cleaned_body = clean_text(document_body)

    cleaned_documents.append(
        f"--- DOCUMENT {header.group(1)} ---\n{document_title}\n{cleaned_body}"
    )

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

OUTPUT_FILE.write_text("\n\n".join(cleaned_documents) + "\n", encoding="utf-8")
