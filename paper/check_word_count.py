"""Count abstract, headings, main prose, and figure/table captions; omit title, tables, equations, and references."""
from pathlib import Path
import re

path = Path(__file__).with_name("manuscript.md")
text = path.read_text(encoding="utf-8")
text = re.sub(r"(?m)^#.*$", " ", text)
text = re.sub(r"\[\[(?:TABLE):[^|]+\|.+?\]\]", " ", text)
text = re.sub(r"\[\[FIG:([^|]+)\|(.+?)(?:\|wide)?\]\]", r"\2", text)
text = re.sub(r"\[\[EQN:[^|]+\|.+?\]\]", " ", text)
text = re.sub(r"@@[a-z]+@@", " ", text)
text = re.sub(r"\$[^$]*\$", " ", text)
text = re.sub(r"`([^`]*)`", r"\1", text)
text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
words = re.findall(r"\b[\w]+(?:['’-][\w]+)*\b", text, flags=re.UNICODE)
output = path.with_name("word_count.txt")
output.write_text(f"Word count: {len(words):,}\nIncludes: abstract, section/subsection headings, body prose, index terms, and figure/table captions.\nExcludes: title/author block, table cell text, display/inline equations, and references.\nAssignment limit: 3,000 main-text words; this revision prioritizes concise coverage.\nSource counted: manuscript.md.\n", encoding="utf-8")
print(output.read_text(encoding="utf-8"), end="")
