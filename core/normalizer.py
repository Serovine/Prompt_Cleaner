import re

def normalize_tag(tag: str) -> str:
    if not tag:
        return ""
    
    normalized = tag.lower()
    normalized = normalized.strip()
    normalized = normalized.strip("()[]{}")
    normalized = normalized.replace("_", " ")
    normalized = re.sub(r":\d+(\.\d+)?$", "", normalized)
    normalized = normalized.strip()

    return normalized