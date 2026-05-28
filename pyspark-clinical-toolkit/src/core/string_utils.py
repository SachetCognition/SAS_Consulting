"""String/list utilities - replaces Roland's SAS string macros."""


def words(s: str, delim: str = " ") -> int:
    """Count words in string. Replaces %words macro."""
    if not s or not s.strip():
        return 0
    if delim == " ":
        return len(s.split())
    return len([x for x in s.split(delim) if x])


def quotelst(items: list[str], quote: str = '"') -> list[str]:
    """Quote each item in list. Replaces %quotelst macro."""
    return [f"{quote}{item}{quote}" for item in items]


def commas(items: list[str]) -> str:
    """Join items with commas. Replaces %commas macro."""
    return ", ".join(items)


def remove(source: str, target: str, delim: str = " ") -> str:
    """Remove target words from source string. Replaces %remove macro."""
    source_words = source.split(delim) if delim != " " else source.split()
    target_words = set(target.split(delim) if delim != " " else target.split())
    return delim.join(w for w in source_words if w not in target_words)


def removew(source: str, target: str) -> str:
    """Remove target word from source (word-boundary aware). Replaces %removew."""
    words_list = source.split()
    return " ".join(w for w in words_list if w != target)


def nodup(s: str, delim: str = " ") -> str:
    """Remove duplicate words preserving order. Replaces %nodup macro."""
    seen: set[str] = set()
    result: list[str] = []
    items = s.split(delim) if delim != " " else s.split()
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return delim.join(result)


def prefix(items: list[str], pre: str) -> list[str]:
    """Add prefix to each item. Replaces %prefix macro."""
    return [f"{pre}{item}" for item in items]


def suffix(items: list[str], suf: str) -> list[str]:
    """Add suffix to each item. Replaces %suffix macro."""
    return [f"{item}{suf}" for item in items]


def match(list1: list[str], list2: list[str]) -> list[str]:
    """Return items in list1 that also appear in list2. Replaces %match."""
    set2 = set(list2)
    return [item for item in list1 if item in set2]
