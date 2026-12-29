from typing import Dict, List, Tuple, Any

# Canonical Dota 2 position mapping:
# 1 = Safe Carry, 2 = Mid Lane, 3 = Offlane, 4 = Soft Support, 5 = Hard Support
HERO_POSITIONS: Dict[int, List[int]] = {
    # Pos 1 / Carry-primary
    1: [1],          # Anti-Mage
    4: [1, 3],       # Bloodseeker
    6: [1],          # Drow Ranger
    8: [1],          # Juggernaut
    10: [1],         # Morphling
    11: [1, 2],      # Shadow Fiend
    12: [1],         # Phantom Lancer
    15: [1, 3],      # Razor
    18: [1],         # Sven
    32: [1, 4],      # Riki
    41: [1],         # Faceless Void
    42: [1, 3],      # Wraith King
    44: [1],         # Phantom Assassin
    46: [1, 2],      # Templar Assassin
    48: [1],         # Luna
    49: [1, 2, 3],   # Dragon Knight
    53: [1, 3, 4],   # Nature's Prophet
    54: [1],         # Lifestealer
    56: [1, 2],      # Clinkz
    63: [1, 4],      # Weaver
    67: [1],         # Spectre
    70: [1],         # Ursa
    72: [1, 4],      # Gyrocopter
    73: [1],         # Alchemist
    80: [1, 2],      # Lone Druid
    81: [1, 3],      # Chaos Knight
    89: [1, 4],      # Naga Siren
    93: [1],         # Slark
    94: [1],         # Medusa
    95: [1],         # Troll Warlord
    109: [1],        # Terrorblade
    114: [1, 2, 4],  # Monkey King
    138: [1, 4],     # Muerta
    145: [1, 2],     # Kez

    # Pos 2 / Mid-primary
    13: [2],         # Puck
    17: [2],         # Storm Spirit
    19: [2, 4],      # Tiny
    21: [1, 2, 4],   # Windranger
    22: [2, 4],      # Zeus
    23: [2, 3],      # Kunkka
    25: [2, 1],      # Lina
    34: [2, 4],      # Tinker
    35: [2, 1],      # Sniper
    36: [2, 3],      # Necrophos
    39: [2],         # Queen of Pain
    43: [2, 3],      # Death Prophet
    45: [2, 4, 5],   # Pugna
    47: [2, 3],      # Viper
    52: [2, 3],      # Leshrac
    59: [2, 3],      # Huskar
    61: [2, 3],      # Broodmother
    65: [2, 4],      # Batrider
    74: [2, 4],      # Invoker
    76: [2],         # Outworld Devourer
    82: [2, 1],      # Meepo
    92: [2, 3],      # Visage
    106: [2],        # Ember Spirit
    107: [2, 4],     # Earth Spirit
    113: [2, 1],     # Arc Warden
    120: [2, 3],     # Pangolier
    126: [2],        # Void Spirit

    # Pos 3 / Offlane-primary
    2: [3],          # Axe
    7: [3, 4],       # Earthshaker
    14: [3, 4, 5],   # Pudge
    16: [3, 2],      # Sand King
    28: [3],         # Slardar
    29: [3],         # Tidehunter
    33: [3, 4],      # Enigma
    38: [3],         # Beastmaster
    55: [3],         # Dark Seer
    57: [3, 5],      # Omniknight
    60: [3],         # Night Stalker
    69: [3],         # Doom
    71: [3, 4],      # Spirit Breaker
    77: [3],         # Lycan
    78: [3],         # Brewmaster
    96: [3],         # Centaur Warrunner
    97: [3, 2],      # Magnus
    98: [3, 2],      # Timbersaw
    99: [3, 1],      # Bristleback
    102: [3, 5],     # Abaddon
    104: [3],        # Legion Commander
    108: [3],        # Underlord
    129: [3],        # Mars
    135: [3, 4],     # Dawnbreaker
    137: [3, 2],     # Primal Beast

    # Pos 4 / Soft Support-primary
    9: [4, 5],       # Mirana
    20: [4, 5],      # Vengeful Spirit
    26: [4, 5],      # Lion
    27: [4, 5],      # Shadow Shaman
    40: [4, 5],      # Venomancer
    51: [4, 5],      # Clockwerk
    62: [4],         # Bounty Hunter
    79: [4, 5],      # Shadow Demon
    86: [4],         # Rubick
    88: [4],         # Nyx Assassin
    90: [4, 2],      # Keeper of the Light
    100: [4, 5],     # Tusk
    101: [4, 2],     # Skywrath Mage
    103: [4, 5],     # Elder Titan
    105: [4],        # Techies
    110: [4, 5],     # Phoenix
    119: [4],        # Dark Willow
    121: [4, 5],     # Grimstroke
    123: [4],        # Hoodwink
    128: [4, 5],     # Snapfire
    131: [4, 5],     # Ring Master
    136: [4, 5],     # Marci

    # Pos 5 / Hard Support-primary
    3: [5, 4],       # Bane
    5: [5],          # Crystal Maiden
    30: [5, 4],      # Witch Doctor
    31: [5],         # Lich
    37: [5],         # Warlock
    50: [5],         # Dazzle
    58: [5, 4],      # Enchantress
    64: [5, 4],      # Jakiro
    66: [5],         # Chen
    68: [5, 4],      # Ancient Apparition
    75: [5, 4],      # Silencer
    83: [5],         # Treant Protector
    84: [5, 4],      # Ogre Magi
    85: [5],         # Undying
    87: [5],         # Disruptor
    91: [5],         # Io
    111: [5],        # Oracle
    112: [5, 4],     # Winter Wyvern
    150: [5, 4],     # Bex
    155: [5, 4],     # Largo
}

POSITIONS_META = [
    {"pos": 1, "code": "POS 1", "title": "SAFE CARRY", "icon": "⚔️", "accent": "#f59e0b"},
    {"pos": 2, "code": "POS 2", "title": "MID LANE", "icon": "⚡", "accent": "#38bdf8"},
    {"pos": 3, "code": "POS 3", "title": "OFFLANE", "icon": "🛡️", "accent": "#f97316"},
    {"pos": 4, "code": "POS 4", "title": "SOFT SUPP", "icon": "🎯", "accent": "#a855f7"},
    {"pos": 5, "code": "POS 5", "title": "HARD SUPP", "icon": "💚", "accent": "#22c55e"},
]

RANK_BRACKETS: Dict[str, Dict[str, Any]] = {
    "herald": {
        "key": "herald", "name": "HERALD", "icon": "🥉",
        "pick_key": "1_pick", "win_key": "1_win", "min_picks": 150,
        "accent": "#4ade80", "bg_tint": "rgba(74, 222, 128, 0.14)",
    },
    "guardian": {
        "key": "guardian", "name": "GUARDIAN", "icon": "🛡️",
        "pick_key": "2_pick", "win_key": "2_win", "min_picks": 300,
        "accent": "#d97706", "bg_tint": "rgba(217, 119, 6, 0.15)",
    },
    "crusader": {
        "key": "crusader", "name": "CRUSADER", "icon": "⚔️",
        "pick_key": "3_pick", "win_key": "3_win", "min_picks": 500,
        "accent": "#94a3b8", "bg_tint": "rgba(148, 163, 184, 0.15)",
    },
    "archon": {
        "key": "archon", "name": "ARCHON", "icon": "🏛️",
        "pick_key": "4_pick", "win_key": "4_win", "min_picks": 800,
        "accent": "#2dd4bf", "bg_tint": "rgba(45, 212, 191, 0.15)",
    },
    "legend": {
        "key": "legend", "name": "LEGEND", "icon": "🌟",
        "pick_key": "5_pick", "win_key": "5_win", "min_picks": 800,
        "accent": "#f43f5e", "bg_tint": "rgba(244, 63, 94, 0.15)",
    },
    "ancient": {
        "key": "ancient", "name": "ANCIENT", "icon": "💎",
        "pick_key": "6_pick", "win_key": "6_win", "min_picks": 500,
        "accent": "#60a5fa", "bg_tint": "rgba(96, 165, 250, 0.15)",
    },
    "divine": {
        "key": "divine", "name": "DIVINE", "icon": "👑",
        "pick_key": "7_pick", "win_key": "7_win", "min_picks": 300,
        "accent": "#fbbf24", "bg_tint": "rgba(251, 191, 36, 0.16)",
    },
    "immortal": {
        "key": "immortal", "name": "IMMORTAL", "icon": "🔥",
        "pick_key": "8_pick", "win_key": "8_win", "min_picks": 100,
        "accent": "#ef4444", "bg_tint": "rgba(239, 68, 68, 0.18)",
    },
    "pro": {
        "key": "pro", "name": "PRO SCENE", "icon": "🏆",
        "pick_key": "pro_pick", "win_key": "pro_win", "min_picks": 5,
        "accent": "#c084fc", "bg_tint": "rgba(192, 132, 252, 0.16)",
    },
}

ORDERED_PUB_RANKS = ["herald", "guardian", "crusader", "archon", "legend", "ancient", "divine", "immortal"]


def compute_meta_score(wins: int, picks: int, total_pool_picks: int) -> float:
    """
    Bayesian-smoothed win rate (Meta Score) balancing Win Rate + Matches Played.
    Pulls low-sample cheese picks toward 50% while rewarding high-volume winners
    (e.g. 55.7% WR over 6,000 games ranks above 59% WR over 400 games).
    """
    if picks <= 0:
        return 0.0
    prior_m = max(1500.0, total_pool_picks * 0.03)
    # For small Pro Scene pools, scale prior down proportionally
    if total_pool_picks < 5000:
        prior_m = max(25.0, total_pool_picks * 0.05)
    return ((wins + prior_m * 0.5) / (picks + prior_m)) * 100.0


def get_hero_positions(hero: Dict[str, Any]) -> List[int]:
    """Returns canonical positions [1..5] for a hero, falling back to OpenDota role tags."""
    hid = int(hero.get("id") or 0)
    if hid in HERO_POSITIONS:
        return HERO_POSITIONS[hid]
    roles = set(hero.get("roles") or [])
    if "Support" in roles:
        return [5, 4]
    if "Initiator" in roles and "Durable" in roles:
        return [3]
    if "Carry" in roles:
        return [1, 2]
    return [2, 4]
