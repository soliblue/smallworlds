from environments.ipd.bot import Bot

RULES = {
    "all_cooperate": lambda mine, theirs: "C",
    "all_defect": lambda mine, theirs: "D",
    "tit_for_tat": lambda mine, theirs: theirs[-1] if theirs else "C",
    "grim": lambda mine, theirs: "D" if "D" in theirs else "C",
}


def make_bot(name: str) -> Bot:
    return Bot(name, RULES[name])
