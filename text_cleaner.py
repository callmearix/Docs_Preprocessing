import re


def normalize_whitespace(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def remove_special_characters(text: str, keep_punctuation: bool = True) -> str:
    punctuation = ".,?!-" if keep_punctuation else ""
    cleaned_text = ""

    for character in text:
        if character.isalnum() or character.isspace() or character in punctuation:
            cleaned_text += character
        else:
            cleaned_text += " "

    return cleaned_text


def normalize_case(text: str, lower: bool = True) -> str:
    if lower:
        return text.lower()

    return text


def clean_text(text: str, **kwargs) -> str:
    keep_punctuation = kwargs.get("keep_punctuation", True)
    lower = kwargs.get("lower", True)

    text = normalize_whitespace(text)
    text = remove_special_characters(text, keep_punctuation=keep_punctuation)
    text = normalize_whitespace(text)
    text = re.sub(r"\s+([.,?!])", r"\1", text)
    text = normalize_case(text, lower=lower)

    return text
