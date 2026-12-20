import re

VAGUE = ["modern", "simple", "clean", "fast", "asap", "soon", "user-friendly",
         "professional", "nice", "good", "attractive", "minimal", "scalable",
         "robust", "high quality", "beautiful", "sleek", "quick"]

DELIVERABLES = ["page", "pages", "website", "web app", "site", "app", "dashboard",
                "form", "api", "database", "login", "payment", "blog", "menu",
                "contact", "home", "admin", "report", "export", "csv", "pdf",
                "search", "chat", "bot", "script", "landing", "portfolio",
                "store", "cart", "checkout", "newsletter"]

SLOTS = {
    "Deadline": [r"\bby\s+[A-Za-z0-9 ,/]{3,30}", r"\bdue\b", r"\bdeadline\b",
                 r"\blaunch\w*\b", r"\basap\b", r"\bsoon\b"],
    "Budget": [r"budget[^.;\n]{0,40}", r"[\u20b9$]\s?[\d,]+", r"\brs\.?\s?[\d,]+"],
    "Who supplies content": [r"\bwe (?:will )?(?:supply|provide)\b[^.;\n]{0,40}",
                             r"\bclient (?:will )?(?:supply|provide)\b[^.;\n]{0,40}",
                             r"\bwe have (?:the )?(?:photos|logo|content|copy)\b"],
    "Sign-off": [r"\bapprov\w*", r"\bsign[- ]?off\b"],
    "Audience": [r"\bfor (?:our|the) [a-z ]{3,25}", r"\busers?\b", r"\bcustomers?\b"],
}

QUESTIONS = {
    "Deadline": "What is the latest acceptable launch date?",
    "Budget": "What is the budget, and does it include hosting?",
    "Who supplies content": "Who is writing the text and supplying the photos?",
    "Sign-off": "Who signs the work off, and at which points?",
    "Audience": "Who is this for, and what should they do on it?",
}


def split_clauses(text):
    parts = re.split(r"(?<=[.!?;])\s+|\n+|\s*[\u2022\-\*]\s+", text)
    out = []
    for p in parts:
        p = p.strip().strip("-\u2022*").strip()
        if p:
            out.append(p)
    return out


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
        supplies_assets = bool(re.search(r"\b(we|client|they) (?:will )?(?:supply|provide)\b|\bwe have (?:the )?(?:photos|logo|content|copy)\b", low))
        if supplies_assets:
            confirmed.append(c)
        elif vague and not has_deliverable:
            unclear.append((c, "vague wording: " + ", ".join(vague)))
        elif vague and has_deliverable and not has_number:
            unclear.append((c, "vague wording: " + ", ".join(vague)))
        elif has_deliverable or has_number or has_money:
            confirmed.append(c)
        else:
            unclear.append((c, "no concrete deliverable in this line"))

    found = {}
    for slot, patterns in SLOTS.items():
        hit = None
        for pat in patterns:
            m = re.search(pat, raw, flags=re.IGNORECASE)
            if m:
                hit = m.group(0).strip()
                break
        found[slot] = hit

    missing = [s for s in SLOTS if not found[s]]
    questions = [QUESTIONS[s] for s in missing]

    checklist = []
    for c in confirmed:
        low = c.lower()
        if any(re.search(r"\b" + re.escape(d) + r"\b", low) for d in DELIVERABLES):
            checklist.append(c)

    return {
        "source": raw,
        "confirmed": confirmed,
        "unclear": unclear,
        "found": found,
        "missing": missing,
        "questions": questions,
        "checklist": checklist,
    }


def to_brief(r):
    lines = ["PROJECT BRIEF (draft)", "", "The request, unchanged:", r["source"], ""]
    lines.append("Confirmed requirements")
    lines.extend(["- " + c for c in r["confirmed"]] or ["- none found"])
    lines.append("")
    lines.append("Needs clarifying")
    lines.extend(["- " + c + "  (" + why + ")" for c, why in r["unclear"]] or ["- none found"])
    lines.append("")
    lines.append("Decisions still missing")
    for slot in r["missing"]:
        lines.append("- " + slot)
    if not r["missing"]:
        lines.append("- none, all covered")
    lines.append("")
    lines.append("Deliverables checklist")
    lines.extend(["- [ ] " + c for c in r["checklist"]] or ["- [ ] Deliverables: to be confirmed"])
    lines.append("")
    lines.append("Questions for the client")
    if r["questions"]:
        lines.extend([str(i) + ". " + q for i, q in enumerate(r["questions"], 1)])
    else:
        lines.append("1. Nothing urgent; the request is specific enough.")
    return "\n".join(lines)
