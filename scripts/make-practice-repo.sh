#!/bin/sh
# make-practice-repo.sh — builds a tiny git repo with two real bugfix commits.
# Usage: sh scripts/make-practice-repo.sh <target-dir>
# The history is deterministic so evaluation tasks can be mined from it.
set -eu

target="${1:-}"
if [ -z "$target" ]; then
  echo "Usage: sh scripts/make-practice-repo.sh <target-dir>" >&2
  exit 2
fi
if [ -e "$target" ] && [ -n "$(ls -A "$target" 2>/dev/null)" ]; then
  echo "Refusing to use a non-empty directory: $target" >&2
  exit 1
fi

mkdir -p "$target/src" "$target/tests"
cd "$target"
git init -q
git config user.name "Practice Author"
git config user.email "practice@example.invalid"
git config core.autocrlf false

commit() {
  # $1 = ISO date, $2 = message
  git add -A
  GIT_AUTHOR_DATE="$1" GIT_COMMITTER_DATE="$1" git commit -q -m "$2"
}

cat > src/textkit.py <<'EOF'
"""Small text helpers used by the practice repository."""


def word_count(text):
    """Return the number of words in text."""
    return len(text.split(" "))


def truncate(text, limit):
    """Shorten text to at most limit characters, adding an ellipsis when cut."""
    if len(text) <= limit:
        return text
    return text[:limit] + "..."


def slugify(text):
    """Turn text into a lowercase, dash-separated slug."""
    return "-".join(text.lower().split())
EOF

cat > tests/test_textkit.py <<'EOF'
from textkit import slugify, truncate, word_count


def test_word_count_simple():
    assert word_count("hello big world") == 3


def test_truncate_short_text_unchanged():
    assert truncate("hi", 10) == "hi"


def test_slugify_basic():
    assert slugify("Hello World") == "hello-world"
EOF
commit "2026-11-02T10:00:00" "chore: initial textkit helpers"

cat > README.md <<'EOF'
# textkit

Tiny text helpers used to practice evaluating coding agents.
EOF
commit "2026-11-03T10:00:00" "docs: add readme"

cat > src/textkit.py <<'EOF'
"""Small text helpers used by the practice repository."""


def word_count(text):
    """Return the number of words in text.

    Any run of whitespace separates words; an empty text has zero words.
    """
    words = text.split()
    return len(words)


def truncate(text, limit):
    """Shorten text to at most limit characters, adding an ellipsis when cut."""
    if len(text) <= limit:
        return text
    return text[:limit] + "..."


def slugify(text):
    """Turn text into a lowercase, dash-separated slug."""
    return "-".join(text.lower().split())
EOF
cat >> tests/test_textkit.py <<'EOF'


def test_word_count_empty_text_is_zero():
    assert word_count("") == 0


def test_word_count_ignores_repeated_spaces():
    assert word_count("a   b") == 2
EOF
commit "2026-11-10T10:00:00" "fix(textkit): word_count miscounts empty text and repeated spaces #1"

cat > src/textkit.py <<'EOF'
"""Small text helpers used by the practice repository."""

ELLIPSIS = "..."


def word_count(text):
    """Return the number of words in text.

    Any run of whitespace separates words; an empty text has zero words.
    """
    words = text.split()
    return len(words)


def truncate(text, limit):
    """Shorten text to at most limit characters, ellipsis included."""
    if len(text) <= limit:
        return text
    if limit <= len(ELLIPSIS):
        return text[:limit]
    return text[: limit - len(ELLIPSIS)] + ELLIPSIS


def slugify(text):
    """Turn text into a lowercase, dash-separated slug."""
    return "-".join(text.lower().split())
EOF
cat >> tests/test_textkit.py <<'EOF'


def test_truncate_respects_limit_with_ellipsis():
    assert truncate("abcdefghij", 8) == "abcde..."


def test_truncate_tiny_limit_has_no_ellipsis():
    assert truncate("abcdefghij", 2) == "ab"
EOF
commit "2026-11-17T10:00:00" "fix(textkit): truncate result exceeds the limit once the ellipsis is added #2"

echo "Practice repo ready at: $target"
git log --oneline
