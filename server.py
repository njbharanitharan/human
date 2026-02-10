from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Dict, List, Tuple

from flask import Flask, jsonify, request, send_from_directory

app = Flask(__name__, static_folder=".", static_url_path="")


SYNONYMS: Dict[str, List[str]] = {
    "ai": ["algorithmic", "machine-made", "automated"],
    "content": ["copy", "text", "material"],
    "real": ["genuine", "authentic", "true"],
    "human": ["people", "person", "human-made"],
    "written": ["authored", "crafted", "composed"],
    "change": ["revise", "alter", "adjust"],
    "every": ["each", "all", "every single"],
    "word": ["term", "token", "expression"],
    "give": ["provide", "deliver", "offer"],
    "alternative": ["option", "substitute", "replacement"],
    "tool": ["utility", "instrument", "system"],
    "make": ["create", "build", "craft"],
    "use": ["apply", "employ", "utilize"],
    "improve": ["refine", "enhance", "elevate"],
    "simple": ["clean", "plain", "straightforward"],
    "good": ["strong", "solid", "great"],
    "best": ["top", "leading", "finest"],
    "fast": ["quick", "rapid", "swift"],
    "slow": ["gradual", "unhurried", "sluggish"],
    "because": ["since", "as", "given that"],
    "and": ["plus", "as well as", "along with"],
    "or": ["or else", "alternatively", "otherwise"],
    "but": ["however", "yet", "still"],
    "if": ["when", "provided that", "in case"],
    "then": ["next", "after that", "so"],
    "this": ["this here", "that", "this one"],
    "that": ["that one", "the one", "it"],
    "these": ["these here", "those", "the following"],
    "those": ["those ones", "these", "the ones"],
    "is": ["is", "remains", "stands"],
    "are": ["are", "remain", "stand"],
    "was": ["was", "remained", "stood"],
    "were": ["were", "remained", "stood"],
    "with": ["alongside", "using", "together with"],
    "for": ["for", "for the sake of", "in favor of"],
    "to": ["to", "toward", "in order to"],
    "from": ["from", "out of", "sourced from"],
    "in": ["in", "inside", "within"],
    "on": ["on", "upon", "over"],
    "at": ["at", "by", "around"],
    "by": ["by", "via", "through"],
    "about": ["about", "regarding", "concerning"],
    "like": ["like", "similar to", "akin to"],
    "more": ["additional", "extra", "further"],
    "less": ["fewer", "reduced", "smaller"],
    "not": ["not", "never", "no"],
    "very": ["highly", "deeply", "extremely"],
    "really": ["truly", "genuinely", "honestly"],
    "important": ["key", "critical", "vital"],
    "clear": ["obvious", "plain", "transparent"],
    "help": ["assist", "support", "aid"],
    "start": ["begin", "launch", "kick off"],
    "end": ["finish", "close", "wrap up"],
    "idea": ["concept", "notion", "thought"],
    "result": ["outcome", "effect", "resulting"],
    "example": ["sample", "illustration", "case"],
    "show": ["display", "reveal", "demonstrate"],
    "say": ["state", "mention", "note"],
    "tell": ["inform", "let know", "explain"],
    "ask": ["request", "inquire", "question"],
    "build": ["construct", "develop", "assemble"],
    "create": ["produce", "craft", "generate"],
    "write": ["compose", "draft", "author"],
    "read": ["review", "scan", "go through"],
    "think": ["consider", "reflect", "reason"],
    "feel": ["sense", "experience", "perceive"],
    "learn": ["study", "grasp", "pick up"],
    "move": ["shift", "relocate", "travel"],
    "work": ["operate", "function", "perform"],
    "useful": ["handy", "helpful", "practical"],
    "humanize": ["soften", "naturalize", "make human"],
    "rewrite": ["rephrase", "redraft", "restyle"],
    "paraphrase": ["reword", "restate", "recast"],
    "provide": ["offer", "supply", "deliver"],
    "ensure": ["make sure", "guarantee", "secure"],
    "trust": ["confidence", "belief", "assurance"],
    "precise": ["accurate", "exact", "careful"],
    "serious": ["focused", "committed", "dedicated"],
    "remove": ["eliminate", "strip", "take out"],
    "add": ["include", "insert", "attach"],
    "option": ["choice", "alternative", "route"],
    "people": ["humans", "folks", "individuals"],
    "use": ["apply", "employ", "utilize"],
    "say": ["state", "express", "note"],
    "make": ["build", "create", "produce"],
    "get": ["receive", "obtain", "gain"],
    "show": ["demonstrate", "reveal", "present"],
    "need": ["require", "depend on", "call for"],
    "want": ["aim for", "seek", "desire"],
    "good": ["strong", "solid", "high-quality"],
    "bad": ["poor", "weak", "subpar"],
    "big": ["large", "major", "significant"],
    "small": ["minor", "compact", "limited"],
    "easy": ["simple", "straightforward", "low-effort"],
    "hard": ["difficult", "challenging", "tough"],
    "fast": ["quick", "rapid", "swift"],
    "slow": ["gradual", "unhurried", "sluggish"],
    "start": ["begin", "kick off", "launch"],
    "end": ["finish", "wrap up", "conclude"],
    "also": ["as well", "additionally", "too"],
    "because": ["since", "as", "given that"],
    "so": ["therefore", "as a result", "thus"],
    "however": ["still", "yet", "nevertheless"],
    "important": ["critical", "key", "material"],
    "clear": ["evident", "plain", "transparent"],
    "help": ["support", "assist", "enable"],
    "look": ["seem", "appear", "look"],
    "think": ["believe", "consider", "judge"],
    "idea": ["concept", "notion", "approach"],
    "result": ["outcome", "effect", "impact"],
    "example": ["instance", "illustration", "case"],
    "change": ["modify", "revise", "adjust"],
    "increase": ["raise", "boost", "expand"],
    "decrease": ["reduce", "lower", "trim"],
}

TONE_ADJUST: Dict[str, Dict[str, List[str]]] = {
    "casual": {
        "important": ["big", "key", "major"],
        "help": ["help out", "lend a hand", "back up"],
        "use": ["use", "run with", "lean on"],
    },
    "formal": {
        "help": ["assist", "facilitate", "support"],
        "show": ["demonstrate", "exhibit", "present"],
        "make": ["construct", "produce", "establish"],
    },
    "professional": {
        "help": ["support", "assist", "enable"],
        "show": ["demonstrate", "outline", "present"],
        "make": ["build", "develop", "deliver"],
        "use": ["apply", "leverage", "utilize"],
        "important": ["critical", "key", "material"],
        "ensure": ["ensure", "make sure", "guarantee"],
        "clear": ["clear", "evident", "transparent"],
        "good": ["strong", "solid", "high-quality"],
    },
    "academic": {
        "show": ["demonstrate", "illustrate", "evidence"],
        "think": ["consider", "evaluate", "analyze"],
        "important": ["salient", "critical", "essential"],
    },
}


TOKEN_RE = re.compile(r"[A-Za-z]+(?:'[A-Za-z]+)?|\d+|\s+|[^\w\s]+")
SENTENCE_SPLIT_RE = re.compile(r"([.!?])")
NEGATIONS = {"not", "never", "no", "none", "nobody", "nothing", "nowhere", "n't"}
CONNECTOR_FILLERS = [
    "in practice",
    "to be clear",
    "that said",
    "for context",
    "in short",
    "on balance",
]

LEAD_INS = [
    "Overall",
    "In brief",
    "In practical terms",
    "At a high level",
    "In summary",
]

PHRASE_SWAPS: List[Tuple[re.Pattern, str]] = [
    (re.compile(r"\bwe can\b", re.IGNORECASE), "we are able to"),
    (re.compile(r"\bwe will\b", re.IGNORECASE), "we will"),
    (re.compile(r"\bI think\b", re.IGNORECASE), "I believe"),
    (re.compile(r"\bfor example\b", re.IGNORECASE), "for instance"),
    (re.compile(r"\bin order to\b", re.IGNORECASE), "to"),
    (re.compile(r"\bthat means\b", re.IGNORECASE), "which means"),
    (re.compile(r"\bmake sure\b", re.IGNORECASE), "ensure"),
    (re.compile(r"\bget\b", re.IGNORECASE), "receive"),
    (re.compile(r"\bhelp\b", re.IGNORECASE), "support"),
    (re.compile(r"\ba lot of\b", re.IGNORECASE), "many"),
    (re.compile(r"\bkind of\b", re.IGNORECASE), "somewhat"),
    (re.compile(r"\bsort of\b", re.IGNORECASE), "somewhat"),
    (re.compile(r"\bvery\b", re.IGNORECASE), "highly"),
    (re.compile(r"\breally\b", re.IGNORECASE), "truly"),
    (re.compile(r"\bas soon as possible\b", re.IGNORECASE), "promptly"),
    (re.compile(r"\bif you want to\b", re.IGNORECASE), "if you choose to"),
    (re.compile(r"\bno matter\b", re.IGNORECASE), "regardless of"),
    (re.compile(r"\bfind out\b", re.IGNORECASE), "determine"),
    (re.compile(r"\bset up\b", re.IGNORECASE), "configure"),
    (re.compile(r"\bmake it\b", re.IGNORECASE), "render it"),
    (re.compile(r"\bmake this\b", re.IGNORECASE), "render this"),
    (re.compile(r"\bmake that\b", re.IGNORECASE), "render that"),
]


@dataclass
class Replacement:
    original: str
    chosen: str
    alternatives: List[str]
    safe: bool


def preserve_case(template: str, replacement: str) -> str:
    if template.isupper():
        return replacement.upper()
    if template.istitle():
        return replacement.capitalize()
    return replacement


def is_protected(token: str, protect: str) -> bool:
    if protect == "none":
        return False
    if token.isdigit() and protect in {"numbers", "names_numbers"}:
        return True
    if protect == "names_numbers" and token.istitle() and len(token) > 2:
        return True
    return False


def choose_alternative(word: str, tone: str, mode: str) -> Tuple[str, List[str], bool]:
    word_lower = word.lower()
    tone_map = TONE_ADJUST.get(tone, {})
    base = tone_map.get(word_lower) or SYNONYMS.get(word_lower) or []
    safe = True

    if base:
        chosen = base[0]
        return chosen, base, safe

    if mode == "aggressive":
        # Fallback: keep original when no reliable alternative exists
        safe = False
        chosen = word_lower
        alternatives = [word_lower]
        return chosen, alternatives, safe

    return word_lower, [word_lower], safe


def split_sentences(text: str) -> List[str]:
    parts = SENTENCE_SPLIT_RE.split(text)
    sentences = []
    buffer = ""
    for part in parts:
        if part in {".", "!", "?"}:
            buffer += part
            sentences.append(buffer.strip())
            buffer = ""
        else:
            buffer += part
    if buffer.strip():
        sentences.append(buffer.strip())
    return [s for s in sentences if s]


def apply_rhythm(sentences: List[str], humanize: str) -> List[str]:
    if not sentences:
        return sentences
    adjusted: List[str] = []
    max_len = 28 if humanize == "balanced" else 24 if humanize == "high" else 20
    for sentence in sentences:
        words = sentence.split()
        if len(words) > max_len and "," in sentence:
            parts = [p.strip() for p in sentence.split(",") if p.strip()]
            adjusted.extend([p + "." if not p.endswith((".", "!", "?")) else p for p in parts])
        else:
            adjusted.append(sentence)
    if humanize in {"high", "max"} and len(adjusted) > 2:
        merged = []
        idx = 0
        while idx < len(adjusted):
            if idx < len(adjusted) - 1 and len(adjusted[idx].split()) < 6:
                merged.append(adjusted[idx].rstrip(".") + ", " + adjusted[idx + 1].lstrip())
                idx += 2
            else:
                merged.append(adjusted[idx])
                idx += 1
        return merged
    return adjusted


def sprinkle_fillers(text: str, enable: bool) -> str:
    if not enable:
        return text
    sentences = split_sentences(text)
    if len(sentences) < 2:
        return text
    enriched = []
    for idx, sentence in enumerate(sentences):
        if idx % 2 == 1:
            filler = CONNECTOR_FILLERS[idx % len(CONNECTOR_FILLERS)]
            enriched.append(f"{filler}, {sentence[0].lower() + sentence[1:] if len(sentence) > 1 else sentence}")
        else:
            enriched.append(sentence)
    return " ".join(enriched)

def shuffle_clauses(sentence: str) -> str:
    if "," not in sentence:
        return sentence
    parts = [p.strip() for p in sentence.split(",") if p.strip()]
    if len(parts) < 2:
        return sentence
    head = parts[0]
    tail = parts[1:]
    return ", ".join(tail + [head])


def build_term_set(terms: str) -> set:
    if not terms:
        return set()
    return {t.strip().lower() for t in terms.split(",") if t.strip()}

def apply_phrase_swaps(text: str, tone: str) -> str:
    swapped = text
    for pattern, replacement in PHRASE_SWAPS:
        swapped = pattern.sub(replacement, swapped)
    if tone == "professional":
        swapped = re.sub(r"\bI\b", "We", swapped)
        swapped = re.sub(r"\bI am\b", "We are", swapped)
    return swapped


def apply_contractions(text: str, tone: str, humanize: str) -> str:
    if tone in {"formal", "academic"}:
        return text
    if humanize != "max":
        return text
    contractions = {
        r"\bit is\b": "it's",
        r"\bthat is\b": "that's",
        r"\bthere is\b": "there's",
        r"\bthere are\b": "there're",
        r"\bwe are\b": "we're",
        r"\bwe have\b": "we've",
        r"\bdo not\b": "don't",
        r"\bdoes not\b": "doesn't",
        r"\bdid not\b": "didn't",
        r"\bcan not\b": "can't",
        r"\bcannot\b": "can't",
        r"\bwill not\b": "won't",
        r"\bshould not\b": "shouldn't",
        r"\bwould not\b": "wouldn't",
    }
    contracted = text
    for pattern, replacement in contractions.items():
        contracted = re.sub(pattern, replacement, contracted, flags=re.IGNORECASE)
    return contracted


def strengthen_rewrite(sentences: List[str], humanize: str, tone: str) -> List[str]:
    if humanize != "max":
        return sentences
    rewritten = []
    for idx, sentence in enumerate(sentences):
        s = sentence
        # Break long "because" chains into two sentences
        if " because " in s and len(s.split()) > 16:
            parts = s.split(" because ", 1)
            s = f"{parts[0].strip()}. This is because {parts[1].strip()}"
        # Add lead-in rhythm every third sentence
        if idx % 3 == 1:
            lead = LEAD_INS[idx % len(LEAD_INS)]
            if not s.lower().startswith(lead.lower()):
                s = f"{lead}, {s[0].lower() + s[1:] if len(s) > 1 else s}"
        # Add a short emphasis line for very long sentences
        if len(s.split()) > 28:
            s = s.rstrip(".") + ". The point is to keep it precise and readable."
        rewritten.append(s)
    return rewritten


def paraphrase_text(
    text: str,
    mode: str,
    tone: str,
    protect: str,
    length: str,
    humanize: str,
    fillers: bool,
    preserve_negations: bool,
    preserve_terms: bool,
    terms: str,
) -> Tuple[str, List[Replacement]]:
    tokens = TOKEN_RE.findall(text)
    replacements: List[Replacement] = []
    output_tokens: List[str] = []
    term_set = build_term_set(terms) if preserve_terms else set()

    for token in tokens:
        if token.isspace() or re.fullmatch(r"[^\w\s]+", token):
            output_tokens.append(token)
            continue

        if preserve_negations and token.lower() in NEGATIONS:
            output_tokens.append(token)
            replacements.append(Replacement(token, token, [token], True))
            continue

        if term_set and token.lower() in term_set:
            output_tokens.append(token)
            replacements.append(Replacement(token, token, [token], True))
            continue

        if is_protected(token, protect):
            output_tokens.append(token)
            replacements.append(Replacement(token, token, [token], True))
            continue

        replacement, alternatives, safe = choose_alternative(token, tone, mode)
        replacement = preserve_case(token, replacement)
        alternatives = [preserve_case(token, alt) for alt in alternatives]

        output_tokens.append(replacement)
        replacements.append(Replacement(token, replacement, alternatives, safe))

    result = "".join(output_tokens)

    result = apply_phrase_swaps(result, tone)
    sentences = split_sentences(result)
    if humanize in {"high", "max"}:
        sentences = [shuffle_clauses(s) for s in sentences]
    sentences = strengthen_rewrite(sentences, humanize, tone)
    sentences = apply_rhythm(sentences, humanize)
    result = " ".join(sentences)
    result = sprinkle_fillers(result, fillers)
    result = apply_contractions(result, tone, humanize)

    if length == "shorter":
        result = re.sub(r"\s+", " ", result).replace(" very ", " ").replace(" really ", " ")
    elif length == "longer":
        result = result.replace(".", ", which is notable.") if "." in result else result + " which is notable."

    return result, replacements


def human_likeness_score(text: str) -> int:
    words = re.findall(r"[A-Za-z']+", text)
    if not words:
        return 0
    unique_ratio = len(set(w.lower() for w in words)) / len(words)
    sentences = split_sentences(text)
    lengths = [len(s.split()) for s in sentences] if sentences else [len(words)]
    avg_len = sum(lengths) / len(lengths)
    variance = sum((l - avg_len) ** 2 for l in lengths) / len(lengths)
    rhythm = min(1.0, variance / 20.0)
    lex = min(1.0, unique_ratio / 0.65)
    score = int((lex * 55 + rhythm * 45) * 100 / 100)
    return max(1, min(99, score))


@app.route("/")
def index():
    return send_from_directory(".", "index.html")


@app.route("/paraphrase", methods=["POST"])
def paraphrase():
    data = request.get_json(force=True)
    text = (data.get("text") or "").strip()
    mode = data.get("mode", "safe")
    tone = data.get("tone", "neutral")
    protect = data.get("protect", "names_numbers")
    length = data.get("length", "same")
    humanize = data.get("humanize", "balanced")
    fillers = bool(data.get("fillers", True))
    preserve_negations = bool(data.get("preserveNegations", True))
    preserve_terms = bool(data.get("preserveTerms", True))
    terms = data.get("terms", "")

    paraphrase_text_output, replacements = paraphrase_text(
        text,
        mode,
        tone,
        protect,
        length,
        humanize,
        fillers,
        preserve_negations,
        preserve_terms,
        terms,
    )
    score = human_likeness_score(paraphrase_text_output)

    response = {
        "paraphrase": paraphrase_text_output,
        "score": score,
        "alternatives": [
            {
                "original": rep.original,
                "chosen": rep.chosen,
                "alternatives": rep.alternatives,
                "safe": rep.safe,
            }
            for rep in replacements
        ],
    }

    return jsonify(response)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
