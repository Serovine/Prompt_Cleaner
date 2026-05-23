from typing import List

def parse_prompt(prompt_text: str) -> List[str]:

    if not prompt_text:
        return []

    tags = prompt_text.split(",")

    cleaned_tags = []

    for tag in tags:
        clean_tag = tag.strip()

        if clean_tag:
            cleaned_tags.append(clean_tag)
    return cleaned_tags

def count_tags(tags: List[str]) -> int:
    """ Count total tags."""
    return len(tags)