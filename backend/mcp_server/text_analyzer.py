import re
from collections import Counter

WORDS_PER_MINUTE = 200
# Letters and digits in any language, with inner apostrophes and hyphens.
WORD = re.compile(r"[^\W_]+(?:['’\-][^\W_]+)*")
SENTENCE_END = re.compile(r"[.!?]+(?=\s|$)")


def analyze(text: str) -> dict:
    words = WORD.findall(text)
    sentences = [part for part in SENTENCE_END.split(text) if WORD.search(part)]
    counts = Counter(word.lower() for word in words)
    return {
        "characters": len(text),
        "characters_without_spaces": sum(not c.isspace() for c in text),
        "words": len(words),
        "unique_words": len(counts),
        "sentences": len(sentences),
        "paragraphs": len([p for p in re.split(r"\n\s*\n", text) if p.strip()]),
        "average_word_length": round(sum(map(len, words)) / len(words), 2) if words else 0,
        "reading_time_seconds": round(len(words) / WORDS_PER_MINUTE * 60),
        "most_common_words": [{"word": w, "count": n} for w, n in counts.most_common(5)],
    }
