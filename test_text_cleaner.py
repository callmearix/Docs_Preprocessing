from text_cleaner import (
    clean_text,
    normalize_case,
    normalize_whitespace,
    remove_special_characters,
)


def test_normalize_whitespace_empty_string():
    assert normalize_whitespace("") == ""


def test_normalize_whitespace_replaces_multiple_spaces_and_newlines():
    text = "  Привет\t\tмир!\n\n Как   дела?  "
    assert normalize_whitespace(text) == "Привет мир! Как дела?"


def test_remove_special_characters_empty_string():
    assert remove_special_characters("") == ""


def test_remove_special_characters_keeps_basic_punctuation():
    text = "Привет, мир! Как дела? Всё хорошо - да."
    assert remove_special_characters(text, keep_punctuation=True) == text


def test_remove_special_characters_removes_punctuation_when_requested():
    text = "Привет, мир! Как дела? Всё хорошо - да."
    result = remove_special_characters(text, keep_punctuation=False)
    assert normalize_whitespace(result) == "Привет мир Как дела Всё хорошо да"


def test_remove_special_characters_replaces_symbols_with_spaces():
    assert remove_special_characters("user_id@phone_id") == "user id phone id"


def test_normalize_case_empty_string():
    assert normalize_case("") == ""


def test_normalize_case_lowercase():
    assert normalize_case("ПРИВЕТ, World!") == "привет, world!"


def test_normalize_case_can_keep_original_case():
    text = "ПрИвЕт, World!"
    assert normalize_case(text, lower=False) == text


def test_clean_text_empty_string():
    assert clean_text("") == ""


def test_clean_text_normalizes_whitespace_symbols_and_case():
    text = "  ПРИВЕТ,\t МИР!  @#$%  "
    assert clean_text(text) == "привет, мир!"


def test_clean_text_can_remove_punctuation_and_keep_case():
    text = "  ПРИВЕТ,   МИР!  (test)  "
    assert clean_text(text, keep_punctuation=False, lower=False) == "ПРИВЕТ МИР test"


def test_clean_text_does_not_leave_space_before_punctuation():
    assert clean_text("слово 😐, слово.") == "слово, слово."
