"""Placing a Tar Extractor, and collecting from it.

    devharness --profile Dev check game-checks/tar_pit.py --use bin/Release/TarExtractor.dll
"""

import math
import time

from valheim_devharness.game import plain

MODS = ["TarExtractor"]
SETTINGS = {"javidahmed64592.tarextractor": {"Tar Extractor": {"Seconds Per Tar": 1, "Max Per Pit": 1}}}

# Flat, open ground in the test world.
SITE = (-283, 283)
PIECE = "piece_tarextractor"
LEFTOVERS = (PIECE, "Tar")


def before_each(game):
    """Start at noon on open ground, unnoticed, with a hammer in hand that builds everything."""
    game.console("tod 0.5")
    game.console("env Clear")
    game.cheat("god", True)
    game.cheat("ghost", True)
    if not game.state()["takesInput"]:
        game.press("Escape")
    game.wait_until(lambda: game.state()["takesInput"], "the windows to close")
    if math.dist(game.state()["position"][::2], SITE) > 50:
        game.console(f"goto {SITE[0]} {SITE[1]}")
        game.wait_until(lambda: arrived(game), "the character to arrive", timeout=60)
        # The ground takes a moment to load around it.
        time.sleep(5)
    for prefab in LEFTOVERS:
        for left in game.find(prefab, radius=60):
            game.remove(left)
    game.move([SITE[0], 600, SITE[1]])
    game.console("nocost on")
    if not hammer(game):
        game.give("Hammer")
    hold_hammer(game, True)
    game.select(PIECE)


def arrived(game):
    """Whether the character is standing still at the site, after the teleport."""
    before = game.state()["position"]
    time.sleep(0.5)
    after = game.state()["position"]
    return math.dist(after[::2], SITE) < 5 and math.dist(before, after) < 0.01 and after[1] > 31


def hammer(game):
    """The hammer in the inventory, or None."""
    return next((item for item in game.state()["inventory"] if item["prefab"] == "Hammer"), None)


def hold_hammer(game, wanted):
    """Have the hammer in hand or not, with its key on the hotbar."""
    if hammer(game)["equipped"] != wanted:
        game.press(str(hammer(game)["slot"][0] + 1))
    game.wait_until(lambda: bool(game.state()["piece"]) == wanted, f"the hammer to be {'in hand' if wanted else 'away'}")


def place(game, at):
    """Try to place the extractor on the ground at a point."""
    game.look_at([at[0], game.state()["position"][1], at[1]])
    time.sleep(0.5)
    game.controls.click("left")
    time.sleep(0.5)


def make_tar_pit(game):
    """Make a tar pit, stand at its edge, and return two points in it that can be built on from there."""
    state = game.state()
    (x, _, z), (east, _, north) = state["position"], state["forward"]
    game.console("location TarPit1")
    time.sleep(3)
    # The game makes it 10 m in front of the character.
    game.move([x + east * 4, 600, z + north * 4])
    time.sleep(0.5)
    return [(x + east * away, z + north * away) for away in (6.5, 8)]


def check_refused_outside_a_tar_pit(game):
    """On ordinary ground it can't be placed, and a message says why."""
    since = game.now()
    place(game, (SITE[0] + 3, SITE[1]))
    game.wait_for_message("Must be placed in a tar pit", since)
    game.expect(not game.find(PIECE), "no extractor to be there")


def check_collects_in_a_tar_pit(game):
    """In a tar pit it can be placed, fills up, and gives its tar. A second one is over the limit of the settings."""
    first, second = make_tar_pit(game)
    place(game, first)
    extractor = game.wait_until(lambda: game.find(PIECE), "the extractor to be placed")[0]
    since = game.now()
    place(game, second)
    game.wait_for_message("already has 1 Tar Extractors", since)

    def level():
        return game.saved(extractor, TarExtractor_level="int")["TarExtractor_level"] or 0

    game.wait_until(lambda: level() >= 3, "three tar to be collected", timeout=20)
    hold_hammer(game, False)
    game.stand_by(extractor)
    game.expect("/200)" in plain(game.thing(extractor)["hover"]), "the extractor to say how full it is")
    since = game.now()
    game.press("E")
    game.wait_for_message("Tar extracted", since)
    game.wait_until(lambda: game.find("Tar") or has_tar(game), "the tar to drop")


def has_tar(game):
    """Whether tar was picked up already."""
    return any(item["prefab"] == "Tar" for item in game.state()["inventory"])
