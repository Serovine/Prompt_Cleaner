# ลำดับ category หลัก สำหรับ auto arrange
CATEGORY_ORDER = {
    "quality control": 1, 
    "rating": 2, 
    "style": 3, 
    "character": 4, 
    "appearance": 5, 
    "face tags": 6, 
    "attire": 7, 
    "posture": 8, 
    "gesture": 9,
    "backgrounds": 10, 
    "location": 11, 
    "composition": 12, 
    "non-human": 13, 
    "object": 14, 
    "general": 15, 
    "nsfw": 16, 
    "lora": 17, 
    "unknown": 18, 
    "negative": 99
}

# แผนผัง Category -> Subcategory ตามโครงสร้างใหม่ล่าสุดของคุณ
SUBCATEGORY_MAP = {
    "quality control": ["score", "quality", "size"],
    "rating": [], 
    "style": ["format", "year", "art style", "art years", "aesthetics", "atmosphere", "techniques", "light effect"],
    "character": ["person count", "looks", "body", "race", "occupation"],
    "appearance": ["eyes color", "eyes focus", "eyes tag", "hair color", "hair length", "hair texture", "hair style", "hair front", "hair parts", "hair buns", "braids", "ears", "mouth parts"],
    "face tags": ["face parts", "emotion", "smile", "mouth"],
    "attire": ["fashion", "styles", "uniform", "fullbody", "tradition", "headwears", "eyewears", "topwears", "neck", "bottomwears", "legwears", "footwear", "hand", "limb", "accessories", "skin exposure"],
    "posture": ["basic", "body move", "body pose", "head pose", "torso pose", "arm pose", "low body pose", "knee location", "foot position"],
    "gesture": [],
    "backgrounds": [],
    "location": [],
    "composition": ["view angle", "perspective", "composition", "lighting", "border", "frame shot"],
    "non-human": [],
    "object": [],
    "general": [],
    "nsfw": [],
    "lora": [],
    "unknown": [],
    "negative": []
}

# ลำดับ subcategory แยกตาม category
SUBCATEGORY_ORDER = {
    "quality control": {
        "score": 1, "quality": 2, "size": 3
    },
    "rating": {
        "safe": 1, "not safe": 2
    },
    "style": {
        "artist style": 1, "art style": 2, "technique": 3, "lighting": 4, "effect": 5
    },
    "character": {
        "person count": 1, "age": 2, "name": 3, "race": 4, "body": 5
    },
    "appearance": {
        "eyes color": 1, "eyes type": 2, "eyes focus": 3,
        "hair color": 4, "hair length": 5, "hair style": 6,
        "hair front": 7, "hair braids": 8, "hair buns": 9,
        "hair texture": 10, "hair parts": 11,
        "ears": 12, "mouth parts": 13
    },
    "face tags": {
        "emotion": 1, "smile type": 2, "mouth": 3,
        "emoji": 4, "face parts": 5, "meme face": 6
    },
    "attire": {
        "headwears": 1, "eyewears": 2, "topwears": 3, "bottomwears": 4,
        "uniforms": 5, "costumes": 6, "legwears": 7, "footwears": 8,
        "bodysuit": 9, "traditional cloth": 10, "accessories": 11,
        "neckwears": 12, "limbs": 13, "skin expose": 14, "misc": 15
    },
    "posture": {
        "basic positions": 1, "body movement": 2, "whole body pose": 3,
        "head pose": 4, "torso pose": 5, "arm pose": 6, "hand pose": 7,
        "low body pose": 8, "2 character pose": 9, "3 character pose": 10,
        "signature pose": 11
    },
    "gesture": {
        "finger gesture": 1, "hand gesture": 2, "body gesture": 3
    },
    "backgrounds": {
        "simple": 1, "descriptive": 2, "related": 3
    },
    "location": {
        "indoors": 1, "outdoors": 2, "building": 3, "other": 4
    },
    "image composition": {
        "view angle": 1, "perspective": 2, "composition": 3,
        "border": 4, "framing": 5, "shot type": 6
    },
    "non-human": {
        "animal": 1, "pet": 2, "mascot": 3, "familiar": 4, "creature": 5
    },
    "object": {
        "chairs": 1, "cups": 2, "foods": 3
    },
    "general": {
        "time": 1
    },
    "lora": {
        "reduce cost": 1, "character": 2
    },
}

# list สำหรับ dropdown ใน UI
CATEGORIES = list(CATEGORY_ORDER.keys())

MODELS = ["all", "illustrious", "pony", "animagine", "sxdl", "noobai"]