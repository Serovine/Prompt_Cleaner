from collections import Counter
from typing import List, Dict
from core.normalizer import normalize_tag

def find_duplicates(tags: List[str]) -> Dict[str, int]:
    normalized_tags = []

    for tag in tags:
        normalized = normalize_tag(tag)
        if normalized:
            normalized_tags.append(normalized)

    counter = Counter(normalized_tags)
    
    duplicates = {}

    for tag, count in counter.items():
        if count > 1:
            duplicates[tag] = count

    return duplicates