"""Which save fields appear in each panel."""

OVERVIEW = [
    "rubies",
    "gold",
    "heroSouls",
    "ancientSouls",
    "highestFinishedZone",
    "currentZoneHeight",
    "totalClicks",
    "totalPlayTime",
]

CURRENCIES = [
    "historicRubies",
    "pendingRaidRubies",
    "totalGold",
    "highestGold",
    "primalSouls",
    "totalHeroSouls",
    "soulsSpent",
    "heroSoulsSacrificed",
    "ancientSoulsTotal",
    "autoclickers",
    "timelapses",
    "candyCanes",
    "forgeCoals",
    "spikedNog",
    "immortalSouls",
]

PROGRESS = [
    "transcendent",
    "numberOfTranscensions",
    "numWorldResets",
    "totalKills",
    "totalBossKills",
    "mostClicksPerSecond",
]

COMBAT = [
    "clickMultiplier",
    "allDpsMultiplier",
    "goldMultiplier",
    "baseClickDamage",
    "baseCriticalClickChance",
    "criticalMultiplier",
    "maxDps",
]

OPTIONS = [
    "soundsEnabled",
    "musicEnabled",
    "clickSFXEnabled",
    "uiSFXEnabled",
    "monsterSFXEnabled",
    "goldFloatersDisabled",
    "damageFloatersDisabled",
    "animatedMonsters",
    "tinyMonsters",
    "buyExactQuantity",
]

PANELS = [
    ("overview", OVERVIEW),
    ("currencies", CURRENCIES),
    ("progress", PROGRESS),
    ("combat", COMBAT),
    ("options", OPTIONS),
]

JSON_BLOCKS = [
    ("heroes", "heroCollection"),
    ("ancients", "ancients"),
    ("outsiders", "outsiders"),
    ("mercenaries", "mercenaries"),
    ("items", "items"),
    ("upgrades", "upgrades"),
    ("achievements", "achievements"),
    ("stats", "stats"),
]

CURATED = {key for _name, keys in PANELS for key in keys}
CURATED.update(key for _name, key in JSON_BLOCKS)
