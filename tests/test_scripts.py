"""Offline tests of the mod's four scripts: each scenario file in tests/lua/ runs in a fresh Lua 5.1 (lupa) with
small stubs of the game, loads the real scripts from scripts/ and checks them against docs/specs (YIELD, CROP,
CLEAR, STORE). Every check names the requirement it checks.
Usage: python tests/test_scripts.py        exit code 0 = all passed"""
import os
import re
import sys

sys.dont_write_bytecode = True

try:
    from lupa import lua51 as lupa_mod     # real Lua 5.1 like the game (lupa 2.x)
except ImportError:                         # pragma: no cover
    import lupa as lupa_mod

PROJ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HERE = os.path.join(PROJ, "tests", "lua")
SCENARIOS = ["yield_scenarios.lua", "crops_scenarios.lua", "clearance_scenarios.lua", "shop_scenarios.lua"]
FAILS = []
COUNT = [0]


def read(rel):
    """A file of the mod; in shipped scripts GIANTS' `continue` becomes `do end`, which lupa can parse."""
    with open(os.path.join(PROJ, rel), encoding="utf-8") as fh:
        text = fh.read()
    if rel.startswith("scripts/"):
        text = re.sub(r"\bcontinue\b", "do end", text)
    return text


def run(scenario):
    lua = lupa_mod.LuaRuntime(unpack_returned_tuples=True)

    def check(ok, msg):
        COUNT[0] += 1
        if not ok:
            FAILS.append("%s: %s" % (scenario, msg))
            print("FAIL %s: %s" % (scenario, msg))

    g = lua.globals()
    g.check = check
    g.readModFile = read
    lua.execute(read("tests/lua/prelude.lua"))
    try:
        lua.execute(read("tests/lua/" + scenario))
    except lupa_mod.LuaError as err:
        FAILS.append("%s: Lua error %s" % (scenario, err))
        print("FAIL %s: Lua error %s" % (scenario, err))


def main():
    for scenario in SCENARIOS:
        run(scenario)
    print("test_scripts: %d checks, %d failed" % (COUNT[0], len(FAILS)))
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
