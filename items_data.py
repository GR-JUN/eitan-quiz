# items_data.py — 装備アイテム定義
# slot: head / weapon / offhand / body / legs / feet / accessory
# unlock_level: そのレベルに上がったとき選択肢として登場
# rarity: common / uncommon / rare / epic / legendary

ITEMS = [
    # Lv1
    {"id":1,  "name":"木の剣",          "emoji":"🗡️", "slot":"weapon",    "unlock_level":1,  "rarity":"common"},
    {"id":2,  "name":"木の杖",          "emoji":"🪄",  "slot":"weapon",    "unlock_level":1,  "rarity":"common"},
    # Lv2
    {"id":3,  "name":"革のヘルメット",  "emoji":"⛑️",  "slot":"head",      "unlock_level":2,  "rarity":"common"},
    {"id":4,  "name":"魔法の帽子",      "emoji":"🎩",  "slot":"head",      "unlock_level":2,  "rarity":"common"},
    # Lv3
    {"id":5,  "name":"革のベスト",      "emoji":"🥋",  "slot":"body",      "unlock_level":3,  "rarity":"common"},
    {"id":6,  "name":"魔法のローブ",    "emoji":"👘",  "slot":"body",      "unlock_level":3,  "rarity":"common"},
    # Lv4
    {"id":7,  "name":"革のズボン",      "emoji":"👖",  "slot":"legs",      "unlock_level":4,  "rarity":"uncommon"},
    {"id":8,  "name":"魔法のスカート",  "emoji":"👗",  "slot":"legs",      "unlock_level":4,  "rarity":"uncommon"},
    # Lv5
    {"id":9,  "name":"革のブーツ",      "emoji":"👢",  "slot":"feet",      "unlock_level":5,  "rarity":"uncommon"},
    {"id":10, "name":"魔法のサンダル",  "emoji":"👡",  "slot":"feet",      "unlock_level":5,  "rarity":"uncommon"},
    # Lv6
    {"id":11, "name":"木の盾",          "emoji":"🛡️", "slot":"offhand",   "unlock_level":6,  "rarity":"uncommon"},
    {"id":12, "name":"魔法書",          "emoji":"📖",  "slot":"offhand",   "unlock_level":6,  "rarity":"uncommon"},
    # Lv7
    {"id":13, "name":"お守り",          "emoji":"🧿",  "slot":"accessory", "unlock_level":7,  "rarity":"uncommon"},
    {"id":14, "name":"銀のブレスレット","emoji":"📿",  "slot":"accessory", "unlock_level":7,  "rarity":"uncommon"},
    # Lv8
    {"id":15, "name":"鉄の剣",          "emoji":"⚔️",  "slot":"weapon",    "unlock_level":8,  "rarity":"rare"},
    {"id":16, "name":"月の杖",          "emoji":"🌙",  "slot":"weapon",    "unlock_level":8,  "rarity":"rare"},
    # Lv9
    {"id":17, "name":"鎖かたびら",      "emoji":"🦺",  "slot":"body",      "unlock_level":9,  "rarity":"rare"},
    {"id":18, "name":"星の衣",          "emoji":"🌌",  "slot":"body",      "unlock_level":9,  "rarity":"rare"},
    # Lv10
    {"id":19, "name":"騎士の兜",        "emoji":"🪖",  "slot":"head",      "unlock_level":10, "rarity":"rare"},
    {"id":20, "name":"賢者の帽子",      "emoji":"🎓",  "slot":"head",      "unlock_level":10, "rarity":"rare"},
    # Lv11
    {"id":21, "name":"騎士のズボン",    "emoji":"🩱",  "slot":"legs",      "unlock_level":11, "rarity":"rare"},
    {"id":22, "name":"星のスカート",    "emoji":"🌠",  "slot":"legs",      "unlock_level":11, "rarity":"rare"},
    # Lv12
    {"id":23, "name":"鉄の盾",          "emoji":"🛡️", "slot":"offhand",   "unlock_level":12, "rarity":"rare"},
    {"id":24, "name":"水晶球",          "emoji":"🔮",  "slot":"offhand",   "unlock_level":12, "rarity":"rare"},
    # Lv13
    {"id":25, "name":"騎士のブーツ",    "emoji":"🥾",  "slot":"feet",      "unlock_level":13, "rarity":"rare"},
    {"id":26, "name":"星のブーツ",      "emoji":"💫",  "slot":"feet",      "unlock_level":13, "rarity":"rare"},
    # Lv14
    {"id":27, "name":"銀のリング",      "emoji":"💍",  "slot":"accessory", "unlock_level":14, "rarity":"rare"},
    {"id":28, "name":"魔法のイヤリング","emoji":"🔵",  "slot":"accessory", "unlock_level":14, "rarity":"rare"},
    # Lv15
    {"id":29, "name":"銀の剣",          "emoji":"🌟",  "slot":"weapon",    "unlock_level":15, "rarity":"epic"},
    {"id":30, "name":"星の杖",          "emoji":"⭐",  "slot":"weapon",    "unlock_level":15, "rarity":"epic"},
    # Lv16
    {"id":31, "name":"金の鎧",          "emoji":"🏆",  "slot":"body",      "unlock_level":16, "rarity":"epic"},
    {"id":32, "name":"天使の衣",        "emoji":"🕊️", "slot":"body",      "unlock_level":16, "rarity":"epic"},
    # Lv17
    {"id":33, "name":"黄金の兜",        "emoji":"✨",  "slot":"head",      "unlock_level":17, "rarity":"epic"},
    {"id":34, "name":"妖精の冠",        "emoji":"🌸",  "slot":"head",      "unlock_level":17, "rarity":"epic"},
    # Lv18
    {"id":35, "name":"金の脚甲",        "emoji":"🥇",  "slot":"legs",      "unlock_level":18, "rarity":"epic"},
    {"id":36, "name":"天使の裾",        "emoji":"🌤️", "slot":"legs",      "unlock_level":18, "rarity":"epic"},
    # Lv19
    {"id":37, "name":"聖なる盾",        "emoji":"✝️",  "slot":"offhand",   "unlock_level":19, "rarity":"epic"},
    {"id":38, "name":"賢者の石",        "emoji":"💡",  "slot":"offhand",   "unlock_level":19, "rarity":"epic"},
    # Lv20
    {"id":39, "name":"勇者のバッジ",    "emoji":"🏅",  "slot":"accessory", "unlock_level":20, "rarity":"epic"},
    {"id":40, "name":"賢者のネックレス","emoji":"💛",  "slot":"accessory", "unlock_level":20, "rarity":"epic"},
    # Lv21
    {"id":41, "name":"空飛ぶ靴",        "emoji":"🌪️", "slot":"feet",      "unlock_level":21, "rarity":"legendary"},
    {"id":42, "name":"虹の靴",          "emoji":"🌈",  "slot":"feet",      "unlock_level":21, "rarity":"legendary"},
    # Lv22
    {"id":43, "name":"聖剣",            "emoji":"⚡",  "slot":"weapon",    "unlock_level":22, "rarity":"legendary"},
    {"id":44, "name":"神聖の杖",        "emoji":"🌠",  "slot":"weapon",    "unlock_level":22, "rarity":"legendary"},
    # Lv23
    {"id":45, "name":"神の鎧",          "emoji":"🔱",  "slot":"body",      "unlock_level":23, "rarity":"legendary"},
    {"id":46, "name":"神の衣",          "emoji":"🌺",  "slot":"body",      "unlock_level":23, "rarity":"legendary"},
    # Lv24
    {"id":47, "name":"神の盾",          "emoji":"🔰",  "slot":"offhand",   "unlock_level":24, "rarity":"legendary"},
    {"id":48, "name":"宇宙の鍵",        "emoji":"🗝️", "slot":"offhand",   "unlock_level":24, "rarity":"legendary"},
    # Lv25
    {"id":49, "name":"王の王冠",        "emoji":"👑",  "slot":"head",      "unlock_level":25, "rarity":"legendary"},
    {"id":50, "name":"女王の冠",        "emoji":"💎",  "slot":"head",      "unlock_level":25, "rarity":"legendary"},
    # Lv26
    {"id":51, "name":"伝説のアミュレット","emoji":"☀️","slot":"accessory", "unlock_level":26, "rarity":"legendary"},
    {"id":52, "name":"龍の鱗",          "emoji":"🐉",  "slot":"accessory", "unlock_level":26, "rarity":"legendary"},
]

ITEMS_BY_ID = {i["id"]: i for i in ITEMS}

RARITY_COLOR = {
    "common":    "#9ca3af",
    "uncommon":  "#4ade80",
    "rare":      "#60a5fa",
    "epic":      "#c084fc",
    "legendary": "#f59e0b",
}

SLOT_LABEL = {
    "head":      "頭",
    "weapon":    "武器",
    "offhand":   "副手",
    "body":      "体",
    "legs":      "脚",
    "feet":      "足",
    "accessory": "アクセ",
}
