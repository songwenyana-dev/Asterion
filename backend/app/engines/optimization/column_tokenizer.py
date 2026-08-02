from __future__ import annotations

import re


def extract_keyword_tokens(column_name: str) -> list[str]:
    """
    Splits a column name into lowercase keyword tokens, correctly
    handling camelCase/PascalCase boundaries in addition to existing
    separators (underscores, spaces, digits).

    Example: "DeliveryCost" -> ["delivery", "cost"]

    This must run on the ORIGINAL (case-preserved) column name.
    Lowercasing first, then tokenizing, destroys the case boundary
    that signals a word break -- which was the root cause of a
    confirmed production bug: "DeliveryCost" tokenized as the single
    blob "deliverycost", matching nothing in MINIMIZE_KEYWORDS,
    silently defaulting the objective direction to "maximize" for an
    obvious cost column. Any compound business column name
    (ProductionCapacity, OperatingCost, TreatmentCost, ...) was
    silently invisible to keyword matching before this fix.
    """

    spaced = re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", column_name)

    spaced = re.sub(r"(?<=[A-Z])(?=[A-Z][a-z])", " ", spaced)

    return re.findall(r"[A-Za-z]+", spaced.lower())