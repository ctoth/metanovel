"""Curated word/phrase lists shared across evals detectors and metrics.

These lists operationalize the craft catalog in reports/prose-craft-principles.md §7
and the ship list in reports/build-synthesis/06-prose-craft.md Part 6. They are
deliberately hand-curated (not learned) so detectors are deterministic and
explainable; every entry traces to an anti-pattern example in those reports or to
common craft-guide knowledge.

All matching against these lists is case-insensitive and word-boundary aware
(see detectors.tier1/tier2 for the compiled patterns). Keep entries lowercase.
"""

from __future__ import annotations

# --- Speech verbs used to identify dialogue tags (T1.1) ------------------------
SPEECH_VERBS: frozenset[str] = frozenset(
    {
        "said", "says", "asked", "asks", "replied", "replies", "whispered",
        "whispers", "shouted", "shouts", "muttered", "mutters", "murmured",
        "murmurs", "cried", "cries", "exclaimed", "exclaims", "announced",
        "announces", "added", "adds", "answered", "answers", "responded",
        "responds", "called", "calls", "hissed", "hisses", "snapped", "snaps",
        "breathed", "breathes", "growled", "growls", "roared", "roars",
        "sighed", "sighs", "stammered", "stammers", "declared", "declares",
        "remarked", "remarks", "observed", "continued", "continues", "began",
        "gasped", "gasps", "pleaded", "yelled", "yells", "screamed", "screams",
        "insisted", "demanded", "demands", "repeated", "repeats", "offered",
        "warned", "explained", "explains",
    }
)

# --- T1.2 redundant default modifiers (adjective already implied by the noun) --
# reports/prose-craft-principles.md L5, C2; Orwell R3 ("completely destroyed").
REDUNDANT_MODIFIER_PHRASES: tuple[str, ...] = (
    "dark night", "cold ice", "hot fire", "hot flame", "wet water", "green grass",
    "blue sky", "loud explosion", "loud bang", "tall giant", "tiny kitten",
    "small kitten", "sharp knife", "bright sun", "round circle", "frozen ice",
    "burning fire", "damp moisture", "unexpected surprise", "sudden surprise",
    "past history", "past memories", "future plans", "final outcome", "end result",
    "brief moment", "sudden jolt", "empty void", "silent hush",
    # Orwell R3 redundant intensifier + absolute pairs
    "completely destroyed", "totally destroyed", "utterly destroyed",
    "very unique", "absolutely essential", "completely eliminated",
    "totally annihilated", "fully complete", "completely finished",
    "actual fact", "true fact", "close proximity", "advance warning",
    "added bonus", "free gift", "each and every", "first and foremost",
)

# --- T1.3 Orwell pretentious / Latinate diction -------------------------------
# Word -> plain-English alternative (reports/prose-craft-principles.md §1 R2/R5).
PRETENTIOUS_DICTION: dict[str, str] = {
    "utilize": "use",
    "utilise": "use",
    "utilization": "use",
    "facilitate": "help",
    "commence": "begin",
    "commenced": "began",
    "endeavor": "try",
    "endeavour": "try",
    "subsequently": "then",
    "demonstrate": "show",
    "approximately": "about",
    "individuals": "people",
    "numerous": "many",
    "sufficient": "enough",
    "purchase": "buy",
    "additional": "more",
    "initiate": "start",
    "terminate": "end",
    "ascertain": "find out",
    "endeavored": "tried",
    "paradigm": "model",
    "dichotomy": "split",
    "juxtaposition": "contrast",
    "aforementioned": "this",
    "heretofore": "until now",
    "per se": "as such",
    "vis-a-vis": "regarding",
}

# --- T1.6 LLM-signature diction (frequency tics far above human fiction) ------
# reports/prose-craft-principles.md §1 R1/R2, §3 L3; 06-prose-craft Part 6.
LLM_SIGNATURE_WORDS: frozenset[str] = frozenset(
    {
        "delve", "delved", "delving", "delves", "tapestry", "testament",
        "resonate", "resonated", "resonates", "resonating", "myriad", "plethora",
        "underscore", "underscored", "underscores", "meticulous", "meticulously",
        "commendable", "nestled", "palpable", "palpably", "kaleidoscope",
        "whirlwind", "symphony", "cacophony", "labyrinth", "labyrinthine",
        "ethereal", "unwavering", "indelible", "poignant", "poignancy",
        "intricate", "intricacies", "multifaceted", "profound", "profoundly",
        "beacon", "testament", "embark", "embarked", "resplendent", "myriads",
        "juxtapose", "juxtaposed", "quintessential", "veritable",
    }
)

# --- T1.4 hedging filler & "began/started to" verbal false limbs --------------
# reports/prose-craft-principles.md §1 R3, C4.
HEDGING_PHRASES: tuple[str, ...] = (
    "it should be noted that", "it is worth noting that", "it is worth mentioning that",
    "it is important to note that", "it is important to mention that",
    "needless to say", "in a manner of speaking", "for all intents and purposes",
    "at the end of the day", "when all is said and done", "it goes without saying",
    "suffice it to say", "in point of fact", "as a matter of fact",
)
# "began to <verb>" / "started to <verb>" / "began <verb>ing" verbal padding.
FILLER_ONSET_VERBS: frozenset[str] = frozenset(
    {"began", "begun", "begins", "started", "starts", "proceeded", "proceeds"}
)

# --- T1.5 cliché / dead-metaphor blocklist (~100 entries) ---------------------
# reports/prose-craft-principles.md §1 R1, CC-notes; common craft-guide clichés.
CLICHES: tuple[str, ...] = (
    "tip of the iceberg", "rollercoaster of emotions", "roller coaster of emotions",
    "slippery slope", "heart pounding in her chest", "heart pounding in his chest",
    "heart pounding in their chest", "shivers down his spine", "shivers down her spine",
    "shiver down his spine", "shiver down her spine", "sent shivers down",
    "chill down his spine", "chill down her spine", "breath he didn't know he was holding",
    "breath she didn't know she was holding", "a breath she hadn't realized",
    "a breath he hadn't realized", "weight of the world", "calm before the storm",
    "time stood still", "time seemed to stand still", "heart skipped a beat",
    "her heart skipped", "his heart skipped", "blood ran cold", "her blood ran cold",
    "his blood ran cold", "blood turned to ice", "a chill ran through",
    "a chill ran down", "wave of relief washed over", "wave of sadness washed over",
    "wave of emotion washed over", "wave of nausea washed over", "washed over her",
    "washed over him", "a lump in her throat", "a lump in his throat",
    "lump formed in", "heart in her throat", "heart in his throat",
    "butterflies in her stomach", "butterflies in his stomach", "knot in her stomach",
    "knot in his stomach", "stomach churned", "stomach dropped", "heart sank",
    "heart leapt", "heart raced", "pit of her stomach", "pit of his stomach",
    "the hair on the back of", "hair stood on end", "goosebumps", "goose bumps",
    "cold sweat", "broke out in a cold sweat", "a single tear", "silent tears",
    "tears streamed down", "tears welled up", "eyes welled", "eyes brimming with tears",
    "choking back tears", "fought back tears", "blinked back tears", "voice cracked",
    "voice trembled", "voice barely above a whisper", "barely above a whisper",
    "deafening silence", "pregnant pause", "with bated breath", "on tenterhooks",
    "nick of time", "in the nick of time", "against all odds", "few and far between",
    "avoid it like the plague", "like the plague", "quiet as a mouse",
    "cool as a cucumber", "white as a sheet", "pale as a ghost", "light as a feather",
    "black as night", "quick as a flash", "in the blink of an eye", "blink of an eye",
    "at the speed of light", "melting pot", "diamond in the rough",
    "needle in a haystack", "storm was brewing", "brewing storm", "eye of the storm",
    "weathered the storm", "ray of hope", "ray of sunshine", "glimmer of hope",
    "flicker of hope", "beacon of hope", "light at the end of the tunnel",
    "end of the tunnel", "point of no return", "last but not least",
    "each and every one", "one and the same", "par for the course",
    "when push comes to shove", "burning the midnight oil", "raining cats and dogs",
    "fit as a fiddle", "sick as a dog", "dead as a doornail", "plain as day",
    "clear as day", "clear as crystal", "crystal clear", "easier said than done",
    "the calm after the storm", "a force to be reckoned with", "sea of faces",
    "a world of difference", "world-weary", "tall dark and handsome",
    "her breath caught", "his breath caught", "breath hitched", "world came crashing down",
    "came crashing down", "shattered into a million pieces", "a million miles away",
)

# --- T2.1 emotion lexicon (named emotions) ------------------------------------
# Chekhov C1, Gardner G3 (name the emotion => must ground it in sensory detail).
EMOTION_WORDS: frozenset[str] = frozenset(
    {
        "sad", "sadness", "sorrow", "sorrowful", "grief", "grieving", "grieved",
        "happy", "happiness", "joy", "joyful", "joyous", "elated", "elation",
        "angry", "anger", "furious", "fury", "rage", "enraged", "irate",
        "fear", "afraid", "fearful", "terror", "terrified", "frightened", "scared",
        "anxious", "anxiety", "nervous", "nervousness", "worried", "worry",
        "dread", "dreadful", "despair", "despairing", "misery", "miserable",
        "delight", "delighted", "love", "loving", "hate", "hatred", "loathing",
        "jealous", "jealousy", "envy", "envious", "guilt", "guilty", "shame",
        "ashamed", "embarrassed", "embarrassment", "excitement", "excited",
        "lonely", "loneliness", "hopeful", "hopeless", "disgust", "disgusted",
        "contempt", "panic", "panicked", "relief", "relieved", "content",
        "contentment", "frustrated", "frustration", "resentment", "resentful",
        "melancholy", "gloom", "gloomy", "heartbroken", "heartbreak", "devastated",
        "overwhelmed", "unease", "uneasy", "apprehension", "apprehensive",
        "bliss", "blissful", "euphoria", "euphoric", "distress", "distressed",
        "anguish", "anguished", "longing", "yearning", "regret", "remorse",
    }
)

# --- T2.2 thought-attribution / cognition verbs (Wood W1, free indirect) ------
# Flagged in close third; metrics.py also computes their density.
THOUGHT_ATTRIBUTION_PATTERNS: tuple[str, ...] = (
    "she realized", "he realized", "they realized", "she realised", "he realised",
    "she knew", "he knew", "they knew", "she felt", "he felt", "they felt",
    "she thought", "he thought", "they thought", "she wondered", "he wondered",
    "she understood", "he understood", "she noticed", "he noticed",
    "she remembered", "he remembered", "she believed", "he believed",
    "it occurred to her", "it occurred to him", "it dawned on her", "it dawned on him",
    "she couldn't help but think", "he couldn't help but think",
    "she found herself thinking", "he found himself thinking",
    "she came to understand", "he came to understand", "she sensed", "he sensed",
)

# --- T2.5 abstract nouns that LLMs use as sentence subjects -------------------
# Gardner G3 ("Silence descended", "Dread filled her"); 06-prose-craft §3.3.
ABSTRACT_SUBJECT_NOUNS: frozenset[str] = frozenset(
    {
        "silence", "darkness", "tension", "dread", "fear", "hope", "despair",
        "sadness", "grief", "joy", "anger", "rage", "love", "hatred", "evil",
        "beauty", "justice", "fate", "destiny", "doubt", "confusion", "chaos",
        "peace", "calm", "stillness", "emotion", "realization", "understanding",
        "awareness", "anticipation", "excitement", "anxiety", "unease", "relief",
        "loneliness", "guilt", "shame", "pride", "courage", "determination",
        "exhaustion", "fatigue", "weariness", "coldness", "warmth", "nausea",
        "panic", "terror", "horror", "gloom", "melancholy", "longing", "sorrow",
        "uncertainty", "clarity", "resolve", "suspicion", "curiosity",
    }
)

# --- T2.6 narrator editorializing patterns (Chekhov C5, CC2) ------------------
EDITORIALIZING_PATTERNS: tuple[str, ...] = (
    "little did she know", "little did he know", "little did they know",
    "it was a testament to", "spoke volumes", "the irony was not lost",
    "a moment she would never forget", "a moment he would never forget",
    "a day she would never forget", "a day he would never forget",
    "and that's when everything changed", "that was when everything changed",
    "everything was about to change", "would change everything",
    "would change her life forever", "would change his life forever",
    "she would come to regret", "he would come to regret",
    "if only she had known", "if only he had known", "as fate would have it",
    "as luck would have it", "in a twist of fate", "in hindsight",
    "a gesture that spoke", "little could she have imagined",
    "little could he have imagined", "the significance of which",
    "she had no way of knowing", "he had no way of knowing",
    "it would be the last time", "for reasons she could not yet understand",
    "for reasons he could not yet understand",
)

# --- Sensory lexicon by modality (T2.1 grounding + metrics modality ratio) ----
# reports/build-synthesis/06-prose-craft §1.2 (Girju: visual is the isolated,
# "safe" sense; interior narration should lean non-visual). Grouped so we can
# report visual vs non-visual ratios.
SENSORY_LEXICON: dict[str, frozenset[str]] = {
    "visual": frozenset(
        {
            "red", "orange", "yellow", "green", "blue", "purple", "violet",
            "crimson", "scarlet", "amber", "golden", "gold", "silver", "gray",
            "grey", "brown", "black", "white", "pale", "bright", "dim", "dark",
            "glint", "gleam", "gleaming", "shimmer", "shimmering", "glow",
            "glowing", "shadow", "shadowed", "flicker", "flickering", "glare",
            "sparkle", "glitter", "glittering", "shine", "shining", "hue",
            "speckled", "mottled", "streaked", "faded", "translucent", "opaque",
            "luminous", "murky", "blurred", "gaunt", "wrinkled", "jagged",
        }
    ),
    "sound": frozenset(
        {
            "sound", "noise", "hum", "humming", "buzz", "buzzing", "crash",
            "creak", "creaked", "creaking", "rustle", "rustling", "echo",
            "echoed", "clang", "clank", "thud", "thump", "clatter", "rattle",
            "whistle", "whine", "screech", "shriek", "murmur", "whisper",
            "roar", "rumble", "rumbling", "hiss", "hissing", "patter", "drip",
            "silence", "quiet", "muffled", "shrill", "resonant", "din", "chime",
            "clink", "snap", "crackle", "groan", "groaned", "wail", "boom",
        }
    ),
    "smell": frozenset(
        {
            "smell", "smelled", "smelling", "scent", "scented", "odor", "odour",
            "aroma", "reek", "reeked", "stench", "stink", "stank", "fragrance",
            "fragrant", "musty", "musk", "acrid", "pungent", "perfume", "whiff",
            "smoky", "rancid", "fetid",
        }
    ),
    "taste": frozenset(
        {
            "taste", "tasted", "flavor", "flavour", "bitter", "sweet", "sour",
            "salty", "savory", "savoury", "tangy", "sugary", "metallic", "bland",
            "spicy", "sweetness", "bitterness", "aftertaste", "tart",
        }
    ),
    "touch": frozenset(
        {
            "rough", "smooth", "soft", "hard", "cold", "warm", "hot", "cool",
            "wet", "dry", "damp", "sticky", "coarse", "silky", "velvet", "velvety",
            "gritty", "slick", "slimy", "prickly", "tender", "sore", "numb",
            "icy", "frozen", "burning", "scorching", "clammy", "greasy", "brittle",
            "jagged", "sharp", "blunt", "feathery", "downy", "grainy", "supple",
            "trembling", "shivering", "throbbing", "ache", "aching", "stinging",
        }
    ),
    "spatial": frozenset(
        {
            "above", "below", "beneath", "underneath", "behind", "beside",
            "edge", "corner", "beyond", "against", "atop", "overhead", "alongside",
            "narrow", "cramped", "vast", "towering", "crooked", "tilted", "slanted",
        }
    ),
}

# Flattened set of all sensory tokens, for the "grounding present?" check (T2.1).
ALL_SENSORY_WORDS: frozenset[str] = frozenset().union(*SENSORY_LEXICON.values())

# Visual vs non-visual partition for the modality-ratio metric (06-prose-craft §1.2).
VISUAL_SENSORY_WORDS: frozenset[str] = SENSORY_LEXICON["visual"]
NONVISUAL_SENSORY_WORDS: frozenset[str] = frozenset().union(
    SENSORY_LEXICON["sound"],
    SENSORY_LEXICON["smell"],
    SENSORY_LEXICON["taste"],
    SENSORY_LEXICON["touch"],
)

# --- T2.8 exposition-dump biographical markers --------------------------------
# Chekhov C4 / Le Guin L6: front-loaded backstory. Best-effort, low-confidence.
BIOGRAPHICAL_MARKERS: tuple[str, ...] = (
    "had always", "had never", "years ago", "years earlier", "as a child",
    "when she was young", "when he was young", "had grown up", "was born",
    "had been born", "for as long as", "ever since", "in those days",
    "back then", "had spent", "had once", "used to", "would often",
    "had come to", "grew up in", "had married", "had lost",
)
