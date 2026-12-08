import pytest

from chunking import chunk_document, chunk_fixed_size, tokenize_by_sentences, tokenize_by_words


def test_chunk_fixed_size_with_overlap():
    tokens = ["a", "b", "c", "d", "e"]

    result = chunk_fixed_size(tokens, chunk_size=3, overlap_size=1)

    assert result == [["a", "b", "c"], ["c", "d", "e"]]


def test_chunk_fixed_size_empty_tokens():
    assert chunk_fixed_size([], chunk_size=3, overlap_size=1) == []


def test_chunk_fixed_size_shorter_than_chunk_size():
    tokens = ["a", "b"]

    result = chunk_fixed_size(tokens, chunk_size=3, overlap_size=1)

    assert result == [["a", "b"]]


def test_chunk_fixed_size_keeps_remainder():
    tokens = ["a", "b", "c", "d", "e", "f", "g"]

    result = chunk_fixed_size(tokens, chunk_size=3, overlap_size=1)

    assert result == [
        ["a", "b", "c"],
        ["c", "d", "e"],
        ["e", "f", "g"],
    ]


def test_chunk_fixed_size_rejects_invalid_parameters():
    with pytest.raises(ValueError):
        chunk_fixed_size(["a", "b"], chunk_size=0, overlap_size=0)

    with pytest.raises(ValueError):
        chunk_fixed_size(["a", "b"], chunk_size=2, overlap_size=2)


def test_tokenize_by_words_keeps_punctuation_with_words():
    assert tokenize_by_words("Привет, мир!") == ["Привет,", "мир!"]


def test_tokenize_by_sentences():
    assert tokenize_by_sentences("Первое предложение. Второе предложение!") == [
        "Первое предложение.",
        "Второе предложение!",
    ]


def test_chunk_document_returns_strings():
    result = chunk_document("a b c d", tokenize_by_words, 3, 1)

    assert result == ["a b c", "c d"]
