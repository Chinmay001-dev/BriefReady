import re
from datetime import datetime, timezone

VAGUE = ["modern", "simple", "clean", "fast", "asap", "soon", "user-friendly",
         "professional", "nice", "good", "attractive", "minimal", "scalable",
         "robust", "high quality", "beautiful", "sleek", "quick"]

DELIVERABLES = ["page", "pages", "website", "web app", "site", "app", "dashboard",
                "form", "api", "database", "login", "payment", "blog", "menu",
                "contact", "home", "admin", "report", "export", "csv", "pdf",
                "search", "chat", "bot", "script", "landing", "portfolio",
                "store", "cart", "checkout", "newsletter", "gallery", "booking",
                "calendar", "map", "upload", "profile", "invoice", "notification",
                "signup", "register", "quiz", "poll", "review", "rating", "video",
                "logo", "deck", "mockup", "wireframe", "icon", "banner", "poster",
                "flyer", "design", "brand"]

# Words that name the people a project is for. A phrase like "for our brand"
# or "for our bakery" names the client, not the audience, so only these count.
AUDIENCE_WORDS = ["customer", "client", "user", "student", "parent", "visitor",
                  "reader", "member", "shopper", "patient", "buyer", "guest",
                  "recruiter", "teacher", "team", "staff", "employee"]

# Someone saying they will send, write or hand over the text, photos or data.
ASSET_PATTERN = (r"\b(?:we|i|client|they)(?:'ll| will| can)? "
                 r"(?:supply|provide|send|write|handle)\b[^.;\n]{0,40}"
                 r"|\bwe have (?:the )?(?:photos|logo|content|copy|images|text)\b")

SLOTS = {
    "Deadline": [r"\bby\s+[A-Za-z0-9 ,/]{3,30}", r"\bdue\b", r"\bdeadline\b",
                 r"\blaunch\w*\b", r"\bgo(?:es)? live\b[^.;\n]{0,20}\b(?:in|on|by|next|this)\s+[A-Za-z0-9 ]{1,15}",
                 r"\basap\b", r"\bsoon\b"],
    "Budget": [r"budget[^.;\n]{0,40}", r"[\u20b9$]\s?[\d,]+", r"\brs\.?\s?[\d,]+"],
    "Who supplies content": [ASSET_PATTERN],
    "Sign-off": [r"\bsigns?\s*[- ]?\s*offs?\b", r"\bapprov\w*"],
    "Audience": [r"\b(?:" + "|".join(w + "s?" for w in AUDIENCE_WORDS) + r")\b"],
}

QUESTIONS = {
    "Deadline": "What is the latest acceptable launch date?",
    "Budget": "What is the budget, and does it include hosting?",
    "Who supplies content": "Who is writing the text and supplying the photos?",
    "Sign-off": "Who signs the work off, and at which points?",
    "Audience": "Who is this for, and what should they do on it?",
}

# A short name for a checklist item: "menu page", "contact page", "website".
# The container word is joined to the word in front of it when that word
# describes it, and anything else is listed on its own.
_DELIVERABLE_WORDS = "|".join(sorted((re.escape(d) for d in DELIVERABLES), key=len, reverse=True))
CHECKLIST_PATTERN = re.compile(r"\b(?:" + _DELIVERABLE_WORDS + r")\b", re.IGNORECASE)
CONTAINER_PATTERN = re.compile(
    r"\b([a-z0-9][a-z0-9-]*)\s+(page|pages|form|app|site|website|dashboard|store|system|portal)\b",
    re.IGNORECASE)
ARTICLES = {"a", "an", "the", "our", "your", "their", "its", "and", "or", "this", "that"}

DRAFT_FORMAT = "briefready-draft"
DRAFT_VERSION = 2


def split_clauses(text):
    parts = re.split(r"(?<=[.!?;])\s+|\n+|\s*[\u2022\-\*]\s+", text)
    out = []
    for p in parts:
        p = p.strip().strip("-\u2022*").strip()
        if p:
            out.append(p)
    return out


def find_slot(text, slot):
    """The words in text that answer this decision, or None."""
    for pat in SLOTS[slot]:
        m = re.search(pat, text, flags=re.IGNORECASE)
        if m:
            return m.group(0).strip()
    return None


def slot_claimed(clause):
    """Which decision this clause states, if it states one."""
    for slot in SLOTS:
        if find_slot(clause, slot):
            return slot
    return None


def analyse(request_text):
    raw = request_text.strip()
    clauses = split_clauses(raw)
    confirmed, unclear = [], []
    for c in clauses:
        low = c.lower()
        vague = sorted({w for w in VAGUE if re.search(r"\b" + re.escape(w) + r"\b", low)})
        has_deliverable = any(re.search(r"\b" + re.escape(d) + r"\b", low) for d in DELIVERABLES)
        has_number = bool(re.search(r"\d", low))
        has_money = bool(re.search(r"[\u20b9$]|rs\.?\s?\d", low))
        supplies_assets = bool(re.search(ASSET_PATTERN, c, re.IGNORECASE))
        if supplies_assets:
            confirmed.append(c)
        elif vague and not has_deliverable:
            unclear.append((c, "vague wording: " + ", ".join(vague)))
        elif vague and has_deliverable and not has_number:
            unclear.append((c, "vague wording: " + ", ".join(vague)))
        elif has_deliverable or has_number or has_money or slot_claimed(c):
            confirmed.append(c)
        else:
            unclear.append((c, "no concrete deliverable in this line"))

    found = {slot: find_slot(raw, slot) for slot in SLOTS}
    missing = [s for s in SLOTS if not found[s]]
    questions = [QUESTIONS[s] for s in missing]

    checklist = []
    for c in confirmed:
        for item in checklist_items(c):
            if item not in checklist:
                checklist.append(item)

    return {
        "source": raw,
        "confirmed": confirmed,
        "unclear": unclear,
        "found": found,
        "missing": missing,
        "questions": questions,
        "checklist": checklist,
    }


def checklist_items(clause):
    """Short names for the things this clause asks for, not the whole sentence."""
    items, taken = [], []

    for m in CONTAINER_PATTERN.finditer(clause):
        first = m.group(1).lower()
        if first in ARTICLES:
            continue
        item = m.group(0).strip()
        if item.lower() not in [i.lower() for i in items]:
            items.append(item)
        taken.append(m.span())

    for m in CHECKLIST_PATTERN.finditer(clause):
        if any(start <= m.start() < end for start, end in taken):
            continue
        item = m.group(0).strip()
        if item.lower() not in [i.lower() for i in items]:
            items.append(item)
    return items


def clean_answers(answers):
    """Only real, non-empty answers, and only for decisions the app knows."""
    if not answers:
        return {}
    return {slot: str(value).strip() for slot, value in answers.items()
            if slot in SLOTS and str(value).strip()}


def merge_answers(result, answers):
    """The result with the decisions the person answered themselves taken out of missing."""
    answers = clean_answers(answers)
    missing = [s for s in result["missing"] if s not in answers]
    return {**result, "answered": answers, "missing": missing,
            "questions": [QUESTIONS[s] for s in missing]}


def to_brief(r, answers=None):
    answers = clean_answers(answers)
    missing = [s for s in r["missing"] if s not in answers]
    lines = ["PROJECT BRIEF (draft)", "", "The request, unchanged:", r["source"], ""]
    lines.append("Confirmed requirements")
    lines.extend(["- " + c for c in r["confirmed"]] or ["- none found"])
    lines.append("")
    lines.append("Needs clarifying")
    lines.extend(["- " + c + "  (" + why + ")" for c, why in r["unclear"]] or ["- none found"])
    lines.append("")
    lines.append("Decisions still missing")
    lines.extend(["- " + s for s in missing] or ["- none, all covered"])
    if answers:
        lines.append("")
        lines.append("Decisions you filled in (not the client's words)")
        for slot in SLOTS:
            if slot in answers:
                lines.append("- " + slot + ": " + answers[slot] + "   [your input]")
    lines.append("")
    lines.append("Deliverables checklist")
    lines.extend(["- [ ] " + item for item in r["checklist"]] or ["- [ ] Deliverables: to be confirmed"])
    lines.append("")
    lines.append("Questions for the client")
    if missing:
        lines.extend([str(i) + ". " + QUESTIONS[s] for i, s in enumerate(missing, 1)])
    else:
        lines.append("1. Nothing urgent; the request is specific enough.")
    if answers:
        lines.append("")
        lines.append("Note: lines marked [your input] were added by you, not written by the client. Check them before sending.")
    return "\n".join(lines)


def client_message(result, answers=None, client_name=None):
    """A ready-to-paste message to the client, asking only what is still open.

    With a name it opens "Hi Anita," and without one it opens "Hello,". There is
    never a bare "Hi" with nothing after it, and never a space before the comma.
    """
    answers = clean_answers(answers)
    missing = [s for s in result["missing"] if s not in answers]
    name = (client_name or "").strip().rstrip(",;:").strip()
    greeting = "Hi " + name + "," if name else "Hello,"
    lines = [greeting, "", "Thanks for the brief."]
    if not missing:
        lines += ["", "It covers everything I need to get started. I will send the plan next.", "", "Thanks"]
        return "\n".join(lines)
    count = "one thing" if len(missing) == 1 else str(len(missing)) + " things"
    lines += ["", "Before I start, could you confirm " + count + "?", ""]
    for i, slot in enumerate(missing, 1):
        lines.append(str(i) + ". " + QUESTIONS[slot])
    lines += ["", "Once I have these I will put the plan together.", "", "Thanks"]
    return "\n".join(lines)


def build_draft_file(result, brief_text, answers, edited=False, saved_at=None):
    """The file the app saves so a draft can be reopened later without an account."""
    return {
        "format": DRAFT_FORMAT,
        "version": DRAFT_VERSION,
        "saved_at": saved_at or datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "source": result["source"],
        "answers": clean_answers(answers),
        "brief": brief_text,
        "edited": bool(edited),
    }


def read_draft_file(payload):
    """Check a saved draft and give back what the app needs to rebuild it."""
    if not isinstance(payload, dict):
        raise ValueError("that file is not a BriefReady draft")
    if payload.get("format") != DRAFT_FORMAT:
        raise ValueError("that file is not a BriefReady draft")
    version = payload.get("version")
    if not isinstance(version, int) or version < 1:
        raise ValueError("that draft has no readable version number")
    if version > DRAFT_VERSION:
        raise ValueError("that draft was saved by a newer version of BriefReady")
    source = payload.get("source")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("that draft has no request text in it")
    answers = payload.get("answers") or {}
    if not isinstance(answers, dict):
        raise ValueError("that draft's answers are not readable")
    brief = payload.get("brief") or ""
    if not isinstance(brief, str):
        raise ValueError("that draft's text is not readable")
    return {
        "source": source,
        "answers": clean_answers(answers),
        "brief": brief,
        "edited": bool(payload.get("edited")),
        "saved_at": payload.get("saved_at") or "",
    }
