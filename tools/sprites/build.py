"""Generate every fish/item sprite from scratch as simple 16-bit pixel art.

    python3 tools/sprites/build.py            # writes assets/fish/*.png etc.
    python3 tools/sprites/build.py --sheet X  # also writes a preview sheet

Each sprite is 40x40 with a 1px outline. Edit SPECS below to tweak a design.
"""
import os, sys, zlib
from PIL import Image
from draw import Sprite, hexc, light, dark, mix, rect, line, path, ellipse, circle, poly, star
from shapes import *
import templates as T

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
RAINBOW = ["#e84848", "#f89838", "#f8d838", "#58c858", "#4898e8", "#9858d8"]


def F(**kw):
    return lambda s: fish(s, **kw)


def TPL(art, pal, **kw):
    return lambda s: template(s, art, pal, **kw)


def both(*fns):
    def f(s):
        for fn in fns:
            fn(s)
    return f


# ---------------------------------------------------------------- designs
SPECS = {
    # --- Gravitas Waterfall
    "trout": F(body="#8ca870", belly="#e8e0c0", L=24, H=9, pattern=("stripe", "#e87890", 0), extras=("gill",)),
    "mullet": F(body="#8a9cb0", belly="#dce4ea", L=24, H=10, pattern=("stripe", "#6a7c90", -1), extras=("gill",)),
    "largemouth-bass": F(body="#5f8f3a", belly="#e4e0a0", L=23, H=13, mouth="big", pattern=("stripe", "#2f5a24", 0), extras=("gill",)),
    "pike": F(body="#6f8a3a", belly="#e8e0b0", L=28, H=8, p=2.6, tail="fork", pattern=("spots", "#d8e090", 14), mouth="teeth"),
    "grouper": F(body="#8a6a4a", belly="#c8a880", L=24, H=14, tail="round", pattern=("spots", "#5a3a28", 18), mouth="big"),
    "rubbish": TPL(T.CAN, {"c": "#c83838", "W": "#e8e8e8"}),
    "sockeye-salmon": F(body="#d83838", belly="#f0b0a0", fin="#3a6a3a", L=26, H=11, pattern=("front", "#3a7a48"), extras=("gill",)),
    "clownfish": F(body="#f87818", fin="#f89838", L=20, H=12, tail="round", pattern=("bands", [17, 23, 29], "#f8f8f0", 2)),
    "angelfish": F(body="#e8e0c0", fin="#c8b880", L=16, H=16, p=1.7, dorsal="tall", anal="tall", tail="fan", pattern=("bands", [21, 26], "#2a2a38", 2)),
    "anglerfish": F(body="#6a4a3a", belly="#8a6a50", L=20, H=16, tail="round", mouth="teeth", extras=("lure",), eye=2),
    "seahorse": TPL(T.SEAHORSE, {"o": "#f8a838", "f": "#f8d058", "b": "#f8d890", "E": BLACK}),
    "starfish": lambda s: starfish(s, "#f86838"),
    "tanglekelp": TPL(T.KELP, {"k": "#4a9a3a", "E": "#f8e848"}),
    "goldfish": F(body="#f89828", belly="#f8d070", fin="#f8b848", L=18, H=13, tail="long", dorsal="tall"),
    "flounder": lambda s: flounder(s, "#a8885a", "#6a5030"),
    "reefrunner": F(body="#28b8c8", belly="#a8f0e8", L=26, H=9, pattern=("stripe", "#f858a8", -1), extras=("sparkle",)),
    "sawfish": lambda s: shark(s, "#9a8a6a", belly="#e8dcc0", L=24, H=8, variant="saw"),
    "catfish": F(body="#6a6458", belly="#b8b098", L=24, H=11, tail="round", dorsal="low", extras=("whiskers",)),
    "swordfish": F(body="#3858a8", belly="#c8d4e8", L=24, H=10, dorsal="sail", tail="fork", extras=("bill",), mouth=None),
    # --- Aurora Pond
    "orbiting-orchidfish": F(body="#e878d8", belly="#f8c8f0", fin="#b858d8", L=20, H=12, dorsal="tall", tail="fan", pattern=("spots", "#fff8a0", 6), extras=("sparkle",)),
    "weird-algae": TPL(T.ALGAE, {"a": "#68c848", "G": "#d8f878"}),
    "shark-egg": TPL(T.EGG, {"e": "#a07838", "E": "#6a4a20", "t": "#8a6430"}),
    "red-snapper": F(body="#e84848", belly="#f8a898", L=22, H=12, dorsal="spiky"),
    "lionfish": F(body="#e8d8c0", fin="#c85838", L=20, H=11, dorsal="spiky", tail="fan", pattern=("bands", [18, 22, 26], "#c85838", 2)),
    "squid": TPL(T.SQUID, {"m": "#e88888", "W": WHITE, "E": BLACK}),
    "minnow": F(body="#a8b8a0", belly="#e8ece0", L=16, H=6, pattern=("stripe", "#5a6a58", 0)),
    "fresh-fertilizer": TPL(T.SACK, {"s": "#a87848", "t": "#d8c898", "G": "#5a9a3a"}),
    "buried-treasure": TPL(T.CHEST, {"w": "#9a5a28", "G": "#f8c838", "E": BLACK, "m": "#5a4028"}),
    "old-fishing-rod": lambda s: (stick(s, "#8a5a30", 10, 38, 38, 10, 2), s.fill(circle(16, 32, 3), "#b8b8c0"), s.fill(path([(38, 10), (40, 18), (40, 26)]), "#e8e8e8", shade=False)),
    "sunseeker": F(body="#f8c838", belly="#f8f0a0", fin="#f88828", L=22, H=12, dorsal="spiky", extras=("sparkle",)),
    "moonhider": F(body="#b8c8e0", belly="#e8f0f8", fin="#8898c8", L=22, H=12, extras=("crescent",)),
    "blobfish": lambda s: blob(s, "#f0a0b0"),
    "rainbow-snapper": F(body="#e84848", L=22, H=12, dorsal="spiky", pattern=("rainbow", RAINBOW)),
    "skull": TPL(T.SKULL, {"b": "#e8e0c8", "E": "#2a2030", "W": "#ffffff"}),
    "phantom-fang": lambda s: (s.fill(poly([(18, 12), (30, 12), (26, 38), (24, 40)]), "#e8f0ff"), s.fill(poly([(18, 12), (30, 12), (28, 16), (20, 16)]), "#a8b8e8")),
    "mosslurker": TPL(T.KELP, {"k": "#5a7a3a", "E": "#f8c838"}),
    "coconut": lambda s: (orb(s, "#7a4a28", r=10, shine=False), [s.fill(rect(x, y, x + 1, y + 1), "#3a2010", shade=False) for (x, y) in ((21, 19), (26, 19), (23, 23))]),
    "pufferfish": lambda s: puffer(s, "#d8b858", "#f8f0c8", spots="#8a6a28"),
    "dawn-s-devil": F(body="#c83858", belly="#f8a858", fin="#7a1838", L=24, H=13, dorsal="spiky", mouth="teeth", eyecol="#fff27a"),
    "lunar-lurker": F(body="#3a3a78", belly="#7878b8", fin="#202050", L=24, H=13, dorsal="spiky", mouth="teeth", eyecol="#c8f0ff", extras=("crescent",)),
    # --- Shark Shores
    "baby-manta": lambda s: ray(s, "#384868", spots="#c8d8f0", w=10, h=7),
    "dolphin": lambda s: dolphin(s, "#6888b8"),
    "flying-fish": lambda s: (F(body="#5878b8", belly="#d8e0f0", L=22, H=8)(s), s.fill(poly([(24, 24), (14, 12), (32, 18)]), "#a8c8f0")),
    "gallon-grouper": F(body="#6a5a48", belly="#a89878", L=26, H=16, tail="round", pattern=("spots", "#3a2a20", 24), mouth="big"),
    "seagull": TPL(T.SEAGULL, {"w": "#f0f0f0", "g": "#9aa8b8", "Y": "#f8b838", "E": BLACK}, scale=1.4),
    "weird-parasite": TPL(T.PARASITE, {"p": "#a868a8", "W": "#f8f0a0", "E": BLACK}),
    "mako-shark": lambda s: shark(s, "#3868b8"),
    "coral-reef-shark": lambda s: shark(s, "#8a8aa0", pattern="spots"),
    "sand-shark": lambda s: shark(s, "#b8a070", belly="#f0e4c8"),
    "lemon-shark": lambda s: shark(s, "#c8b848", belly="#f4f0c8"),
    "nurse-shark": lambda s: shark(s, "#9a7a58", belly="#d8c0a0", H=11),
    "baby-whale": lambda s: whale(s, "#5878a8", L=20, H=11),
    "krab": TPL(T.CRAB, {"c": "#c83828", "W": WHITE, "E": BLACK}),
    "hammerhead-shark": lambda s: shark(s, "#7888a0", variant="hammer"),
    "megamouth-shark": lambda s: shark(s, "#5a4a5a", belly="#a898a8", H=12, mouth="wide"),
    "great-white-shark": lambda s: shark(s, "#6a7888", mouth="jaws", H=11),
    "blue-whale": lambda s: whale(s, "#4868a8", belly="#a8b8d8", L=28, grooves=True, spout=True),
    "moby": lambda s: whale(s, "#e8e4e0", belly="#f8f8f4", L=28, scars=True),
    "mosasaurus": lambda s: (s.fill(poly([(18, 28), (14, 34), (19, 30)]), "#2a5a5a"), s.fill(poly([(30, 28), (27, 34), (32, 29)]), "#2a5a5a"), shark(s, "#3a7a78", belly="#c8d8b0", L=30, H=9, mouth="jaws", pattern="stripes")),
    "helipricon": lambda s: shark(s, "#7a6a88", variant="spiral"),
    "megalodon": lambda s: shark(s, "#4a5060", belly="#b8b8c0", L=30, H=13, mouth="jaws", variant="scar"),
    "godgazer": lambda s: eyeball(s, "#f8a020", tentacles="#5a3a68"),
    # --- Flood
    "kelpie": TPL(T.KELPIE, {"h": "#3a8a7a", "m": "#2a5a48", "E": "#f8e848", "w": "#4898d8"}),
    "kappa": TPL(T.KAPPA, {"g": "#58a848", "s": "#8a7048", "D": "#3a6a30", "W": "#a8d8f0", "Y": "#f8c838", "E": BLACK}),
    "mermaid": TPL(T.MERMAID, {"h": "#f8b838", "s": "#f8c8a8", "t": "#28a8a8", "f": "#48c8b8", "P": "#c858a8", "E": BLACK}),
    "the-hydra": lambda s: (serpent_neck(s, "#2f7a5a", [(16, 36), (14, 26), (12, 18)], 4, -1),
                             serpent_neck(s, "#2f7a5a", [(24, 36), (24, 24), (25, 14)], 4, 1),
                             serpent_neck(s, "#2f7a5a", [(32, 36), (34, 26), (36, 20)], 4, 1),
                             waves(s, 38, 10, 40)),
    "the-leviathan": lambda s: (eel(s, "#2a4a8a", belly="#6aa0d0", fin="#68d8e8", L=30, T=4, amp=5, freq=1.5, teeth=True, head_r=4), waves(s, 38, 9, 41)),
    "elder-kelpie": TPL(T.KELPIE, {"h": "#4a6a6a", "m": "#c8d8d0", "E": "#f84848", "w": "#2a5a98"}),
    # --- Acid rain
    "dissolved-bone": lambda s: (stick(s, "#d8e0a8", 14, 34, 34, 14, 3), s.fill(circle(13, 33, 2.6) | circle(15, 36, 2.6), "#d8e0a8"), s.fill(circle(34, 12, 2.6) | circle(36, 15, 2.6), "#d8e0a8"), s.dot(24, 23, "#78d838"), s.dot(28, 20, "#78d838")),
    "dissolved-fish": lambda s: (F(body="#8aa878", belly="#c8d8b0", L=22, H=11)(s), s.erase(circle(18, 20, 3) | circle(22, 30, 2)), s.dot(20, 22, "#98f048")),
    "skelefish": lambda s: skelefish(s),
    "brinefish": F(body="#9ab8b8", belly="#e8f0f0", L=22, H=12, pattern=("spots", "#ffffff", 16)),
    "acid-dolphin": lambda s: dolphin(s, "#58a848", belly="#c8f0a8", glow="#d8ff58"),
    "the-brine-phantom": F(body="#3a6858", belly="#5a8878", fin="#204838", L=24, H=14, mouth="teeth", eyecol="#b8ff58", pattern=("spots", "#98e868", 10), dorsal="spiky"),
    "dissolving-danger": lambda s: (F(body="#6aa838", belly="#a8d868", L=24, H=14, mouth="teeth", dorsal="spiky", eyecol="#fff27a")(s), [s.fill(line(x, 31, x, 31 + n), "#a8f048", shade=False) for x, n in ((18, 4), (22, 6), (27, 3))]),
    # --- Drought
    "fried-fish": lambda s: cooked(s, "#d89838", dish="plate"),
    "boiled-fish": lambda s: cooked(s, "#e8c8a8", dish="bowl", extras=("steam",)),
    "roasted-fish": lambda s: cooked(s, "#b8783a", dish="leaf"),
    "oiled-fish": lambda s: (cooked(s, "#c8a838"), s.fill(ellipse(24, 30, 12, 2), "#e8d058")),
    "burnt-fish": lambda s: cooked(s, "#4a3a30", burnt=True),
    "skeletal-serpent": lambda s: eel(s, "#e8e0c8", L=30, T=3, amp=5, freq=1.5, bones=True, head_r=3.5),
    # --- Grand Reef
    "coral-piece": TPL(T.CORAL, {"c": "#f86888", "r": "#a89888"}),
    "clam": TPL(T.CLAM, {"s": "#d8b8a8", "R": "#b08878", "l": "#a88878"}),
    "surgeonfish": F(body="#6878a8", belly="#a8b8d8", fin="#f8c838", L=20, H=13, tail="fork"),
    "crab": TPL(T.CRAB, {"c": "#f86838", "W": WHITE, "E": BLACK}),
    "shrimp": TPL(T.SHRIMP, {"s": "#f88868", "f": "#f86848", "A": "#f8a888", "E": BLACK}),
    "wrasse": F(body="#38b878", belly="#a8f0c8", L=22, H=9, pattern=("stripe", "#f878a8", -1)),
    "pearl": lambda s: orb(s, "#f0e8f0", r=8),
    "cleaner-wrasse": F(body="#4888e8", belly="#e8f0f8", L=22, H=8, pattern=("stripe", "#1a1a30", 0)),
    "bait-box": TPL(T.BAITBOX, {"b": "#3a8ad8", "G": "#f8c838", "H": "#a8a8b8", "W": WHITE, "E": "#d83838"}),
    "damselfish": F(body="#3858d8", belly="#88a8f8", L=18, H=12, tail="fork", dorsal="spiky"),
    "jesterfish": F(body="#a838c8", L=20, H=12, tail="fan", dorsal="spiky", pattern=("rainbow", ["#f8d838", "#a838c8", "#38c8a8", "#f85848", "#a838c8"])),
    "golden-trout": F(body="#f8c030", belly="#f8f0a0", L=24, H=9, pattern=("stripe", "#e85848", 0), extras=("gill", "sparkle")),
    "mackerel": F(body="#3878a8", belly="#e0e8f0", L=24, H=8, pattern=("bars", [16, 19, 22, 25, 28], "#183858")),
    "butterflyfish": F(body="#f8e048", fin="#f8c028", L=16, H=14, tail="fan", dorsal="tall", pattern=("bands", [20, 26], "#f8f8f0", 2)),
    "parrotfish": F(body="#38c8a8", belly="#a8f0d8", fin="#e858a8", L=22, H=13, pattern=("front", "#e858a8")),
    "orange-triggerfish": F(body="#f88828", belly="#f8c888", L=20, H=14, dorsal="tall", tail="fork"),
    "pale-tang": F(body="#d8d8c8", fin="#f8e8a8", L=18, H=14, tail="fork"),
    "blue-tang": F(body="#2858d8", fin="#f8d038", L=20, H=14, tail="fork", pattern=("stripe", "#101838", -2)),
    "red-tang": F(body="#d82838", fin="#f8a838", L=20, H=14, tail="fork"),
    "rainbow-tang": F(body="#d82838", L=20, H=14, tail="fork", pattern=("rainbow", RAINBOW)),
    "chromis-damselfish": F(body="#38d8e8", belly="#c8f8f8", fin="#2888c8", L=18, H=12, dorsal="spiky", extras=("sparkle",)),
    "prismize-goby": F(body="#c8e8f8", belly="#f8f8ff", L=20, H=8, pattern=("rainbow", ["#f8b8c8", "#f8e8a8", "#b8f8c8", "#a8d8f8", "#d8b8f8"]), extras=("sparkle",)),
    "toadfish": F(body="#8a7a48", belly="#c8b888", L=22, H=14, tail="round", pattern=("spots", "#4a3a20", 16), mouth="big", eye=3),
    "translucent-seahorse": TPL(T.SEAHORSE, {"o": "#a8d8f0", "f": "#e8f8ff", "b": "#d8f0ff", "E": "#3858a8"}),
    "manta-ray": lambda s: ray(s, "#283858", spots="#d8e8f8", w=15, h=9),
    "venomfish": F(body="#7838a8", belly="#b878d8", fin="#d8f048", L=22, H=12, dorsal="spiky", mouth="teeth", pattern=("spots", "#d8f048", 8)),
    "reef-titan": TPL(T.TITAN, {"r": "#8a7868", "c": "#f86888", "E": "#f8e848", "W": "#ffffff"}),
    "grand-reef-titan": TPL(T.TITAN, {"r": "#5a6888", "c": "#58e8c8", "E": "#ff5858", "W": "#ffffff"}),
    # --- Rainbow Pond
    "rusty-nail": lambda s: (stick(s, "#a86838", 14, 36, 33, 14, 2), s.fill(line(29, 10, 38, 19, 2), "#7a4a28")),
    "mysterious-tentacle": TPL(T.TENTACLE, {"t": "#a848a8"}),
    "heatfish": F(body="#f85828", belly="#f8c838", L=22, H=12, dorsal="spiky", extras=("sparkle",)),
    "snowfish": F(body="#c8e8f8", belly="#ffffff", fin="#88c8e8", L=20, H=11, pattern=("spots", "#ffffff", 8)),
    "map": TPL(T.MAP, {"p": "#e8d8a8", "G": "#8a6a3a", "R": "#d83838"}),
    "bloomfish": F(body="#f898b8", belly="#f8d8e8", fin="#78c858", L=20, H=12, tail="fan", dorsal="tall", pattern=("spots", "#ffffff", 6)),
    "fallfish": F(body="#d87828", belly="#f8c888", fin="#a83818", L=22, H=11, pattern=("spots", "#f8d838", 8)),
    "white-crab": TPL(T.CRAB, {"c": "#e8e4dc", "W": WHITE, "E": BLACK}),
    "spotted-seahorse": lambda s: (template(s, T.SEAHORSE, {"o": "#58b8e8", "f": "#a8e0f8", "b": "#a8e0f8", "E": BLACK}), [s.dot(x, y, "#f8f058") for (x, y) in ((22, 20), (24, 24), (21, 27), (23, 30), (25, 17))]),
    "damp-lamp": TPL(T.LAMP, {"m": "#3a6a5a", "h": "#8a8a90", "G": "#c8e8d8", "L": "#f8e868"}),
    "sunfish": F(body="#f8b838", belly="#f8e888", fin="#e87828", L=18, H=14, tail="round", extras=("sparkle",)),
    "moonfish": F(body="#5868a8", belly="#a8b8e8", L=20, H=13, extras=("crescent",)),
    "sunken-surfboard": lambda s: (s.fill(poly([(8, 30), (12, 26), (34, 16), (40, 15), (37, 19), (14, 31)]), "#38b8d8"), s.fill(line(11, 29, 38, 17), "#f8f0e0", shade=False), s.fill(rect(20, 24, 22, 26), "#4a8a3a", shade=False)),
    "poisonous-starfish": lambda s: starfish(s, "#a838d8", spots="#d8f848"),
    "harpoon": lambda s: (stick(s, "#8a6040", 10, 38, 34, 14, 2), s.fill(poly([(33, 11), (40, 8), (37, 15)]), "#c8c8d0"), s.fill(poly([(32, 17), (34, 19), (30, 20)]), "#c8c8d0")),
    "fragrant-bass": F(body="#7aa848", belly="#e8f0b0", L=23, H=13, mouth="big", pattern=("spots", "#f8c8e8", 8), extras=("gill",)),
    "spikefish": lambda s: puffer(s, "#88a858", "#d8e8a8", spike="#f8f0c8", r=8),
    "totemfish": F(body="#a8783a", belly="#d8b878", L=22, H=13, tail="fan", pattern=("bars", [16, 20, 24, 28], "#5a3818"), eye=3),
    "flarice-eel": lambda s: eel(s, "#e85828", belly=None, L=28, T=3.5, amp=3, split="#48a8e8"),
    "dogfish": lambda s: shark(s, "#8a7a6a", belly="#d8cbb8", L=24, H=9, pattern="spots"),
    "viperfish": F(body="#283858", belly="#485888", fin="#182038", L=26, H=9, mouth="teeth", eyecol="#c8f8ff", pattern=("spots", "#78d8ff", 10)),
    "dragonfish": lambda s: eel(s, "#2a2a48", fin="#6878f8", L=28, T=3.5, teeth=True),
    "black-pearl": lambda s: orb(s, "#38304a", r=8),
    "gumball-machine": TPL(T.GUMBALL, {"g": "#c8e8f8", "r": "#d83838", "R": "#f85858", "B": "#4888e8", "Y": "#f8d838", "W": "#f8f8f0"}),
    "fungus-alligator": TPL(T.GATOR, {"g": "#4a7a3a", "b": "#a8b878", "m": "#e84848", "s": "#f8f0e0", "W": WHITE, "E": BLACK}, scale=1.4),
    "beach-ball": lambda s: beachball(s),
    "tiki-totem": TPL(T.TIKI, {"t": "#9a6a38", "G": "#f8c838", "E": BLACK, "n": "#7a4a20", "W": "#f8f0e0"}),
    "luminescent-pearl": lambda s: orb(s, "#a8f8f0", r=8, ring="#58d8e8"),
    "rainbow-runningfish": lambda s: (F(body="#e84848", L=22, H=10, pattern=("rainbow", RAINBOW))(s), s.fill(line(22, 29, 19, 35, 2) | line(27, 29, 30, 35, 2), "#f8c8a8")),
    "aurorus-anglerfish": F(body="#384898", belly="#5868b8", L=20, H=16, tail="round", mouth="teeth", extras=("lure",), pattern=("spots", "#88f8d8", 10)),
    "galactic-gazer": lambda s: eyeball(s, "#8848e8", stars=True),
    "cosmic-pearl": lambda s: orb(s, "#5838a8", r=9, stars="#f8f0a8", ring="#a878f8"),
    "the-sun-idol": lambda s: sun(s),
    "the-moon-idol": lambda s: moon(s),
}

# fallback sprites used when a specific sprite is missing
FALLBACKS = {
    "trout": "trout", "bass": "largemouth-bass", "snapper": "red-snapper",
    "catfish": "catfish", "angler": "anglerfish", "marlin": "swordfish",
    "shark": "great-white-shark", "aurora": "orbiting-orchidfish", "reef": "butterflyfish",
    "skeletal": "skelefish", "koi": "goldfish", "dragon": "the-hydra",
}


def make(name):
    s = Sprite(seed=zlib.crc32(name.encode()))
    SPECS[name](s)
    return s.render()


def main():
    out_fish = os.path.join(ROOT, "assets", "fish")
    existing = sorted(f[:-4] for f in os.listdir(out_fish) if f.endswith(".png"))
    missing = [n for n in existing if n not in SPECS]
    if missing:
        sys.exit("no design for: " + ", ".join(missing))
    images = {}
    for name in sorted(SPECS):
        images[name] = make(name)
        images[name].save(os.path.join(out_fish, name + ".png"), optimize=True)
    for fb, src in FALLBACKS.items():
        images[src].save(os.path.join(ROOT, "assets", "sprites", fb + ".png"), optimize=True)
    if "--sheet" in sys.argv:
        dst = sys.argv[sys.argv.index("--sheet") + 1]
        names = sorted(images); cols = 12; cell = 42; z = 3
        rows = (len(names) + cols - 1) // cols
        sheet = Image.new("RGBA", (cols * cell * z, rows * cell * z), (42, 79, 154, 255))
        for i, n in enumerate(names):
            im = images[n].resize((40 * z, 40 * z), Image.NEAREST)
            sheet.paste(im, ((i % cols) * cell * z + z, (i // cols) * cell * z + z), im)
        sheet.save(dst)
    print(f"wrote {len(images)} sprites")


if __name__ == "__main__":
    main()
