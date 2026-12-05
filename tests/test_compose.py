# -*- coding: utf-8 -*-
"""PerfectLab composer and mirror-parity tests.

Run from the custom_nodes directory:  pytest PerfectLab/tests -q

The parity test regenerates web/perfectlab_libraries.js from the Python
sources and fails when the committed copy is stale, so the panel can
never ship fewer chips than the engine has entries.
"""
import os
import subprocess
import sys

import pytest

CUSTOM_NODES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, CUSTOM_NODES)

from PerfectLab.person_node import compose_blocks  # noqa: E402
from PerfectLab.wardrobe_node import compose_look  # noqa: E402
from PerfectLab import perfectlab_studio  # noqa: E402


def test_footwear_color_and_material_ride():
    text = compose_look({
        "top": "a cropped tank top", "bottom": "a pleated mini skirt",
        "footwear": "chunky sneakers", "footwear_color": "white",
        "footwear_material": "leather"})
    assert "leather chunky sneakers in white" in text


def test_footwear_alone_with_color():
    text = compose_look({"footwear": "pool slides", "footwear_color": "gold"})
    assert "pool slides in gold" in text


def test_accessories_take_their_color():
    text = compose_look({"top": "a baby tee",
                         "accessories": ["layered necklaces"], "acc_color": "gold"})
    assert "layered necklaces in gold" in text


def test_headwear_color_prefixes():
    text = compose_look({"top": "a baby tee", "headwear": "a beret", "headwear_color": "red"})
    assert "red beret" in text


def test_none_placeholder_clears_slot():
    text = compose_look({"top": "— none —", "bottom": "cargo shorts"})
    assert "wearing cargo shorts" in text


def test_trigger_leads_and_drops_face_blocks():
    blocks = compose_blocks({
        "trigger": "JW",
        "fields": {"gender": "a young woman", "hair": "beachy curls",
                   "eyes": "emerald green eyes", "skin": "sun-kissed skin",
                   "signature": ["a tiny beauty mark"]}})
    joined = ", ".join(blocks.values())
    assert "JW" in blocks.get("identity", "")
    assert "beachy curls" not in joined          # hair is a face block
    assert "emerald green eyes" not in joined   # eyes ride the face block
    assert "sun-kissed skin" not in joined      # skin rides the skin block
    assert "tiny beauty mark" in joined         # signature stays


def test_trigger_rides_as_suffix_exactly():
    # the LoRA-tag form the engine emits -- the panel preview mirrors it
    blocks = compose_blocks({"trigger": "JW", "fields": {"gender": "a young woman"}})
    assert blocks["identity"] == "a young woman (JW)"


def test_no_trigger_keeps_face_blocks():
    blocks = compose_blocks({"fields": {"hair": "beachy curls", "eyes": "emerald green eyes"}})
    joined = ", ".join(blocks.values())
    assert "beachy curls" in joined
    assert "emerald green eyes" in joined


def test_negative_presets_join_the_custom_line():
    negs = perfectlab_studio._negatives({
        "negative": {"enabled": True,
                     "presets": ["deformed hands, extra fingers", "text, watermark"],
                     "text": "my own line"}}, 2)
    assert "deformed hands, extra fingers" in negs[0]
    assert "text, watermark" in negs[0]
    assert "my own line" in negs[0]


def test_negative_disabled_is_empty():
    negs = perfectlab_studio._negatives({
        "negative": {"enabled": False, "presets": ["text, watermark"], "text": "x"}}, 2)
    assert negs == ["", ""]


def test_lens_rides_the_style_slot():
    config = {"_v": 2,
              "style": {"grade": "cinematic teal and orange grade"},
              "camera": {"framings": {"mode": "all", "set": [], "pin": None},
                         "focus": {"mode": "all", "set": [], "pin": None},
                         "formats": {"mode": "pin", "set": [], "pin": 0},
                         "lens": "an 85mm portrait lens with shallow depth of field"}}
    slots = perfectlab_studio.compose_slots(config, 1, 42)
    assert "85mm" in slots["style"]
    assert "cinematic teal and orange grade" in slots["style"]


def test_blank_session_composes_nothing():
    """no picks and no own lines means no walk-in words: a full reset
    renders an empty prompt, placements and quality line included"""
    prompts, widths, heights, seeds, metas = perfectlab_studio._run_session(
        {"shot": {}, "session": {"count": 3}}, 3, 0, -1)
    assert prompts == ["", "", ""]
    assert widths and heights and len(widths) == len(heights) == 3


def test_full_panel_reset_state_composes_nothing():
    """the REAL panel state: every section present, the walked lists on
    their mode-'all' default, nothing picked. The walk pools are always
    non-empty (the engine walks the whole library), so the blank gate
    must read PICKS, not pools -- a state with all sections used to
    slip past the gate and compose walked poses on a full reset"""
    state = {
        "_v": 2, "off": [],
        "negative": {"enabled": False, "text": "", "presets": []},
        "persona": {"trigger": "", "fields": {}},
        "look": {"looks": [{"name": "Look 1"}]},
        "scene": {"location": "", "weather": "", "details": ""},
        "light": {"setup": "", "hour": -1},
        "style": {"grade": "", "film": "", "palette": ""},
        "pose": {"poses": {"mode": "all", "set": [], "pin": None}},
        "expression": {"arc": "", "expressions": {"mode": "all", "set": [], "pin": None}},
        "camera": {"framings": {"mode": "all", "set": [], "pin": None},
                   "focus": {"mode": "all", "set": [], "pin": None},
                   "formats": {"mode": "pin", "set": [], "pin": 0}},
        "shot": {"main_prompt": "", "custom": "", "style_mode": "natural"},
        "session": {"count": 6},
    }
    prompts, *_ = perfectlab_studio._run_session(state, 6, 0, -1)
    assert prompts == [""] * 6
    # one real pick composes exactly that pick -- no stock words ride along
    state["scene"]["location"] = "a rooftop cafe"
    prompts, *_ = perfectlab_studio._run_session(state, 6, 0, -1)
    assert "rooftop cafe" in prompts[0]
    assert "centered in frame" not in prompts[0], "placement is never auto-injected"
    assert "editorial photography" not in prompts[0], "no stock quality tail"
    # a pinned format opens no words of its own: with nothing else picked
    # the composed prompt stays empty -- a ratio is not a sentence
    state["scene"]["location"] = ""
    state["camera"]["formats"] = {"mode": "pin", "set": [], "pin": 3}
    prompts, *_ = perfectlab_studio._run_session(state, 6, 0, -1)
    assert prompts[0].strip() == ""


def test_one_pick_composes_the_pick_only():
    """the prompt carries the user's choices: one pick composes one line,
    no walk the user never asked for, no stock tail"""
    config = {"_v": 2, "shot": {}, "session": {},
              "scene": {"location": "a rooftop cafe"}}
    prompts, *_ = perfectlab_studio._run_session(config, 1, 0, -1)
    assert "rooftop cafe" in prompts[0]
    assert "centered in frame" not in prompts[0], "placement is never auto-injected"
    assert "editorial photography" not in prompts[0], "no stock quality tail"


def test_hole_seams_dissolve():
    """the cleanup runs until the text stops changing: a single ordered
    pass left '. ,' seams where the wearing strip or the dot-dot collapse
    exposed punctuation no earlier rule would see again"""
    config = {"_v": 2, "shot": {}, "session": {},
              "scene": {"location": "a rooftop cafe"}}
    p = perfectlab_studio._run_session(config, 1, 0, -1)[0][0]
    assert "the setting is a rooftop cafe" in p
    for seam in (". ,", ", .", "  ", "..", ",,", "wearing"):
        assert seam not in p, f"seam {seam!r} survived: {p!r}"
    # picks only: the scene, no auto placement, no stock quality tail
    assert p == "the setting is a rooftop cafe."


def test_clock_hour_reads_the_assistant_phrases():
    config = {"_v": 2, "shot": {}, "session": {}, "light": {"hour": 7}}
    p = perfectlab_studio._run_session(config, 1, 0, -1)[0][0]
    assert "morning light" in p
    assert "hour 7" not in p


def test_shared_persona_blocks_accumulate():
    """hair + hair_color share the hair block, eyes + makeup the face
    block, signature + nails the signature block: every picked value
    rides -- the old per-block overwrite silently dropped all but the
    last field of a block"""
    from PerfectLab.person_node import compose_blocks
    blocks = compose_blocks({"fields": {"hair": "long platinum waves",
                                        "hair_color": "honey blonde"}})
    assert blocks["hair"] == "long platinum waves, honey blonde"
    blocks = compose_blocks({"fields": {"eyes": "pale blue eyes",
                                       "makeup": ["bold red lipstick"]}})
    assert blocks["face"] == "pale blue eyes, bold red lipstick"
    blocks = compose_blocks({"fields": {"signature": "a tiny beauty mark under one eye",
                                        "nails": "French tip manicure"}})
    assert blocks["signature"] == "a tiny beauty mark under one eye, French tip manicure"
    # the free-text signature rides WITH the chips, it does not replace them
    blocks = compose_blocks({"fields": {"signature": "a tiny beauty mark under one eye"},
                             "signature_text": "a thin gold nose ring"})
    assert blocks["signature"] == "a tiny beauty mark under one eye, a thin gold nose ring"
    # the skin keeps its "with" lead while accumulating
    blocks = compose_blocks({"fields": {"skin": "porcelain skin"}})
    assert blocks["skin"] == "with porcelain skin"


def test_trigger_stands_alone_without_identity():
    from PerfectLab.person_node import compose_blocks
    blocks = compose_blocks({"fields": {"hair": "beachy curls"}, "trigger": "JW"})
    assert blocks["identity"] == "a person (JW)"
    assert "hair" not in blocks


def test_switched_off_section_drops_its_slots():
    """a rail dot switches the whole section off: the engine drops the
    slot, light included (it lives inside the scene section in the UI)"""
    config = {"_v": 2, "shot": {}, "session": {"off": ["scene"]},
              "off": ["scene"],
              "scene": {"location": "a rooftop cafe"},
              "light": {"hour": 7}}
    p = perfectlab_studio._run_session(config, 1, 0, -1)[0][0]
    assert "rooftop cafe" not in p
    assert "morning light" not in p
    # persona off: no person, no trigger, even with picks in the state
    config2 = {"_v": 2, "shot": {}, "session": {}, "off": ["persona"],
               "persona": {"trigger": "JW", "fields": {"gender": "a young woman"}}}
    p2 = perfectlab_studio._run_session(config2, 1, 0, -1)[0][0]
    assert "young woman" not in p2
    assert "JW" not in p2


def test_mirror_file_is_fresh():
    repo = ROOT
    gen = os.path.join(repo, "web", "perfectlab_libraries.js")
    before = open(gen, encoding="utf-8").read()
    subprocess.run([sys.executable, os.path.join(repo, "tools", "build_libraries.py")],
                   check=True, capture_output=True)
    after = open(gen, encoding="utf-8").read()
    assert before == after, (
        "web/perfectlab_libraries.js is stale -- a Python library list changed. "
        "Run: python tools/build_libraries.py")


def test_js_compose_look_matches_engine():
    """the panel preview must compose the exact text the engine outputs"""
    import json
    repo = ROOT
    cases = [
        {"top": "a cropped tank top", "top_color": "champagne gold", "top_material": "silk",
         "bottom": "a pleated mini skirt", "bottom_color": "jet black", "bottom_material": "satin",
         "footwear": "chunky sneakers", "footwear_color": "white", "footwear_material": "leather",
         "accessories": ["layered necklaces"], "acc_color": "gold",
         "headwear": "a beret", "headwear_color": "red", "details": "windswept"},
        {"footwear": "pool slides", "footwear_color": "gold"},
        {"headwear": "a beret", "headwear_color": "red"},
        {"top": "— none —", "bottom": "cargo shorts"},
        {"accessories": ["a choker"], "acc_color": "silver"},
    ]
    lib_url = "file:///" + os.path.join(repo, "web", "perfectlab_lib.js").replace("\\", "/")
    code = ("import { composeLook } from '" + lib_url + "';\n" +
            "const cases = " + json.dumps(cases) + ";\n" +
            "console.log(JSON.stringify(cases.map(c => composeLook(c))));")
    r = subprocess.run(["node", "--input-type=module", "-e", code],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    js_results = json.loads(r.stdout)
    for case, js_text in zip(cases, js_results):
        py_text = compose_look(case)
        assert js_text == py_text, f"drift: {case} | js: {js_text} | py: {py_text}"


def test_inline_choices_deterministic_and_nested():
    from PerfectLab.perfectlab_studio import resolve_choices
    t = "a {red|green|blue} dress on a {rainy|sunny} day, {a {one|two} nested}"
    a = resolve_choices(t, 20260204)
    b = resolve_choices(t, 20260204)
    assert a == b, "the same seed must pick the same alternatives"
    assert "{" not in a, "all braces must resolve: " + a
    assert resolve_choices(t, 7) != a or resolve_choices(t, 11) != a,         "some other seed must roll at least one different alternative"


def test_inline_choices_parity_js():
    """the panel preview must pick what the engine picks"""
    import json
    from PerfectLab.perfectlab_studio import resolve_choices
    repo = ROOT
    lib_url = "file:///" + os.path.join(repo, "web", "perfectlab_lib.js").replace("\\", "/")
    cases = [
        ["{red|green|blue} dress", 20260204],
        ["a {rainy|sunny} day and {one|two|three} more", 999],
        ["{a {x|y} nest}", 42],
        ["no braces at all", 5],
        # beyond ASCII the engine hashes UTF-8 bytes -- a Cyrillic word,
        # an emoji: the JS mirror must hash the same bytes, not UTF-16
        ["{красное|зелёное|синее} платье", 20260204],
        ["{😀|😎} mood and {киевский|питерский} вечер", 7],
    ]
    code = ("import { resolveChoices } from '" + lib_url + "';\n" +
            "const cases = " + json.dumps(cases) + ";\n" +
            "console.log(JSON.stringify(cases.map(c => resolveChoices(c[0], c[1]))));")
    r = subprocess.run(["node", "--input-type=module", "-e", code],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    js = json.loads(r.stdout)
    for (text, seed), js_text in zip(cases, js):
        py_text = resolve_choices(text, seed)
        assert js_text == py_text, f"choice drift: {text} | js: {js_text} | py: {py_text}"


def test_walk_order_parity_js():
    """the panel preview must walk the exact order the session walks:
    pin holds, a picked set rotates, everything else walks the whole
    library in the shared xorshift order"""
    import json
    from PerfectLab.shoot_nodes import _walk_order, walk_list
    repo = ROOT
    lib_url = "file:///" + os.path.join(repo, "web", "perfectlab_lib.js").replace("\\", "/")
    cases = [
        # [items, sel, count, seed, salt]
        [["a", "b", "c", "d"], {"mode": "all", "set": [], "pin": None}, 5, 0, 1],
        [["a", "b", "c", "d", "e", "f", "g", "h"], {"mode": "multi", "set": [2, 5], "pin": None}, 4, 0, 0],
        [["a", "b", "c"], {"mode": "pin", "set": [], "pin": 2}, 3, 0, 3],
        [[str(i) for i in range(41)], {"mode": "all", "set": [], "pin": None}, 7, 0, 2],
        # a multi with an EMPTY set falls through to the whole-library walk
        [["a", "b", "c", "d", "e"], {"mode": "multi", "set": [], "pin": None}, 5, 0, 4],
    ]
    code = ("import { walkList } from '" + lib_url + "';\n" +
            "const cases = " + json.dumps(cases) + ";\n" +
            "console.log(JSON.stringify(cases.map(c => walkList(...c))));")
    r = subprocess.run(["node", "--input-type=module", "-e", code],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    js = json.loads(r.stdout)
    for (items, sel, count, seed, salt), js_walk in zip(cases, js):
        py_walk = walk_list(items, sel, count, seed, salt)
        assert js_walk == py_walk, f"walk drift (salt {salt}): js {js_walk} vs py {py_walk}"
    # the order itself is a full permutation, every item exactly once per cycle
    order = _walk_order(41, 2)
    assert sorted(order) == list(range(41))


def test_arc_coupling_parity_js():
    """the arc's per-shot couplings (pose / placement / crop / focus)
    must swap to the SAME replacement on both sides: every library item
    that can ride a feed, crossed with quiet, middle and climax levels
    and several shot indexes -- the swap-heavy states, not just the
    no-op ones"""
    import json
    from PerfectLab.series_nodes import (_pose_for_level, _placement_for_level,
                                         _framing_for_level, _focus_for_level,
                                         PLACEMENTS)
    from PerfectLab.shoot_nodes import POSES, FRAMINGS, FOCUS
    repo = ROOT
    lib_url = "file:///" + os.path.join(repo, "web", "perfectlab_libraries.js").replace("\\", "/")
    lib2 = "file:///" + os.path.join(repo, "web", "perfectlab_lib.js").replace("\\", "/")
    code = ("import { POSE_LIB, FRAMING_LIB, FOCUS_LIB } from '" + lib_url + "';\n"
            + "import { PLACEMENT_LIB } from '" + lib2 + "';\n"
            + "console.log(JSON.stringify({poses: POSE_LIB, places: PLACEMENT_LIB, frames: FRAMING_LIB, focus: FOCUS_LIB}));")
    r = subprocess.run(["node", "--input-type=module", "-e", code],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    js_libs = json.loads(r.stdout)
    assert js_libs["poses"] == POSES, "POSE_LIB drift vs POSES"
    assert js_libs["places"] == PLACEMENTS, "PLACEMENT_LIB drift vs PLACEMENTS"
    assert js_libs["frames"] == FRAMINGS, "FRAMING_LIB drift vs FRAMINGS"
    assert js_libs["focus"] == FOCUS, "FOCUS_LIB drift vs FOCUS"

    from PerfectLab.shoot_nodes import _arc_tables
    arcs = sorted(_arc_tables()[0])
    cases = []   # [fn, feed, item, lvl, i, tier, pose]
    for i in range(4):
        for lvl in (0.05, 0.34, 0.5, 0.66, 0.95):
            for pose in (POSES[0], POSES[-1]):
                cases.append(["pose", POSES, POSES[i % len(POSES)], lvl, i, None, None])
                cases.append(["place", PLACEMENTS, PLACEMENTS[i], lvl, i,
                              i % 2 == 0, None])
                cases.append(["crop", FRAMINGS, FRAMINGS[i % len(FRAMINGS)], lvl, i, None, None])
                cases.append(["focus", FOCUS, FOCUS[i % len(FOCUS)], lvl, i,
                              ["close", "medium", "figure"][i % 3], pose])
    # every library item that can contradict the level gets its own case
    for pose in POSES:
        cases.append(["pose", POSES, pose, 0.05, 0, None, None])
        cases.append(["pose", POSES, pose, 0.95, 3, None, None])
    for pl in PLACEMENTS:
        cases.append(["place", PLACEMENTS, pl, 0.05, 1, False, None])
        cases.append(["place", PLACEMENTS, pl, 0.95, 2, True, None])
    for fr in FRAMINGS:
        cases.append(["crop", FRAMINGS, fr, 0.05, 2, None, None])
        cases.append(["crop", FRAMINGS, fr, 0.95, 1, None, None])
    for fo in FOCUS:
        cases.append(["focus", FOCUS, fo, 0.05, 0, "close", POSES[0]])
        cases.append(["focus", FOCUS, fo, 0.95, 4, "medium", POSES[-1]])

    py = []
    for fn, feed, item, lvl, i, tier, pose in cases:
        if fn == "pose":
            py.append(_pose_for_level(feed, item, lvl, i)[0])
        elif fn == "place":
            py.append(_placement_for_level(item, lvl, i, bool(tier))[0])
        elif fn == "crop":
            py.append(_framing_for_level(feed, item, lvl, i)[0])
        else:
            py.append(_focus_for_level(feed, item, lvl, i, tier, pose)[0])

    lib2_url = "file:///" + os.path.join(repo, "web", "perfectlab_lib.js").replace("\\", "/")
    # Windows caps the command line: the case list rides in a temp file
    import tempfile
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False,
                                     encoding="utf-8") as tf:
        json.dump(cases, tf)
        cases_path = tf.name
    code2 = ("import { poseForLevel, placementForLevel, framingForLevel, focusForLevel } from '"
             + lib2_url + "';\n"
             + "import fs from 'node:fs';\n"
             + "const cases = JSON.parse(fs.readFileSync(process.env.PLX_CASES, 'utf8'));\n"
             + "console.log(JSON.stringify(cases.map(([fn, feed, item, lvl, i, tier, pose]) =>\n"
             + "  fn === 'pose' ? poseForLevel(feed, item, lvl, i)\n"
             + "  : fn === 'place' ? placementForLevel(item, lvl, i, !!tier)\n"
             + "  : fn === 'crop' ? framingForLevel(feed, item, lvl, i)\n"
             + "  : focusForLevel(feed, item, lvl, i, tier, pose))));")
    try:
        r2 = subprocess.run(["node", "--input-type=module", "-e", code2],
                            capture_output=True, text=True, encoding="utf-8",
                            env={**os.environ, "PLX_CASES": cases_path})
    finally:
        os.unlink(cases_path)
    assert r2.returncode == 0, r2.stderr
    js = json.loads(r2.stdout)
    drift = [(c, j, p) for c, j, p in zip(cases, js, py) if j != p]
    assert not drift, f"coupling drift: {drift[:5]}"


def test_wildcard_dir_priority_userdata_first():
    """userdata/perfectlab_wildcards is checked before the older
    user/default/perfectlab_wildcards folder. A file that exists only
    in the older folder is still read later."""
    from PerfectLab.perfectlab_studio import _user_wildcards_dirs
    dirs = [d.replace("\\", "/") for d in _user_wildcards_dirs()]
    assert dirs, "no candidate wildcard dirs at all"
    userdata = [i for i, d in enumerate(dirs)
                if d.endswith("user/default/userdata/perfectlab_wildcards")]
    older = [i for i, d in enumerate(dirs)
             if d.endswith("user/default/perfectlab_wildcards") and "/userdata/" not in d]
    assert userdata and older and userdata[0] < older[0], dirs


def test_user_override_merge_parity_js():
    """the energy / tone / arc override files merge the SAME way on both
    sides: a re-tuned built-in moves in place, a new key joins the
    pool, a custom arc rides arc_seq. Writes the real user files
    temporarily and skips when the user already has their own"""
    import json as _json
    from PerfectLab.shoot_nodes import _user_override_path, arc_seq, arc_levels
    from PerfectLab.series_nodes import (_pose_for_level, _placement_for_level,
                                         _framing_for_level, _focus_for_level,
                                         _tone_light, PLACEMENTS)
    from PerfectLab.shoot_nodes import POSES, FRAMINGS, FOCUS
    energy_path = _user_override_path("perfectlab_energy.json")
    tone_path = _user_override_path("perfectlab_tone.json")
    arcs_path = _user_override_path("perfectlab_arcs.json")
    if not energy_path or not tone_path or not arcs_path:
        pytest.skip("no writable user override target")
    if any(os.path.exists(p) for p in (energy_path, tone_path, arcs_path)):
        pytest.skip("the user keeps their own override files here")

    energy = {"poses": {"lying on the grass": 0.95, "my own spin pose": 0.05},
              "placements": {"deep in the scene": 0.9},
              "framings": {"close-up": 0.95},
              "focuses": {"the fabric texture": 0.95}}
    tone = {"hard lighting": ["tender lighting", "brutal lighting"],
            "candlelit mood": ["airy mood", "candlelit mood"]}
    arcs = {"my own arc": {"kp": [0, 2, 4], "lv": [0.1, 0.5, 0.95]}}
    cases = []
    try:
        for path, data in ((energy_path, energy), (tone_path, tone),
                            (arcs_path, arcs)):
            with open(path, "w", encoding="utf-8") as f:
                _json.dump(data, f)
        # a re-tuned built-in pose contradicts at a quiet point
        cases.append(["pose", "lying on the grass", 0.05, 0, None, None])
        # a custom pose with its own energy rides the feed too
        cases.append(["pose", "my own spin pose", 0.95, 3, None, None])
        cases.append(["place", "deep in the scene", 0.05, 0, False, None])
        cases.append(["crop", "close-up", 0.05, 0, None, None])
        cases.append(["focus", "the fabric texture", 0.05, 0, "medium",
                      POSES[0]])
        py = []
        for fn, item, lvl, i, tier, pose in cases:
            if fn == "pose":
                feed = POSES + (["my own spin pose"]
                                if item == "my own spin pose" else [])
                py.append(_pose_for_level(feed, item, lvl, i)[0])
            elif fn == "place":
                py.append(_placement_for_level(item, lvl, i, bool(tier))[0])
            elif fn == "crop":
                py.append(_framing_for_level(FRAMINGS, item, lvl, i)[0])
            else:
                py.append(_focus_for_level(FOCUS, item, lvl, i, tier, pose)[0])
        py_tone = _tone_light("hard lighting with candlelit mood", 0)[0]
        py_arc = [list(arc_seq("my own arc", 5)),
                  [round(x, 6) for x in arc_levels("my own arc", 5)]]

        repo = ROOT
        libs = "file:///" + os.path.join(repo, "web", "perfectlab_libraries.js").replace("\\", "/")
        lib = "file:///" + os.path.join(repo, "web", "perfectlab_lib.js").replace("\\", "/")
        code = ("import { setUserEnergy, setUserToneSwaps, setUserArcs, poseForLevel, placementForLevel, framingForLevel, focusForLevel, toneLight, arcSeq, arcLevels } from '" + lib + "';\n"
                + "import { POSE_LIB, FRAMING_LIB, FOCUS_LIB } from '" + libs + "';\n"
                + "setUserEnergy(" + _json.dumps(energy) + ");\n"
                + "setUserToneSwaps(" + _json.dumps(tone) + ");\n"
                + "setUserArcs(" + _json.dumps(arcs) + ");\n"
                + "const cases = " + _json.dumps(cases) + ";\n"
                + "const POSE_FEED = item => item === 'my own spin pose' ? [...POSE_LIB, item] : POSE_LIB;\n"
                + "console.log(JSON.stringify({\n"
                + "  swaps: cases.map(([fn, item, lvl, i, tier, pose]) =>\n"
                + "    fn === 'pose' ? poseForLevel(POSE_FEED(item), item, lvl, i)\n"
                + "    : fn === 'place' ? placementForLevel(item, lvl, i, !!tier)\n"
                + "    : fn === 'crop' ? framingForLevel(FRAMING_LIB, item, lvl, i)\n"
                + "    : focusForLevel(FOCUS_LIB, item, lvl, i, tier, pose)),\n"
                + "  tone: toneLight('hard lighting with candlelit mood', 0),\n"
                + "  arc: [arcSeq('my own arc', 5), arcLevels('my own arc', 5)]\n"
                + "}));")
        r = subprocess.run(["node", "--input-type=module", "-e", code],
                           capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, r.stderr
        js = _json.loads(r.stdout)
        drift = [(c, j, p) for c, j, p in zip(cases, js["swaps"], py) if j != p]
        assert not drift, f"override swap drift: {drift}"
        assert js["tone"]["line"] == py_tone, \
            f"tone drift: {js['tone']} vs {py_tone!r}"
        assert list(js["arc"][0]) == py_arc[0], f"arc drift: {js['arc'][0]} vs {py_arc[0]}"
        assert [round(x, 6) for x in js["arc"][1]] == py_arc[1], "arc level drift"
    finally:
        for p in (energy_path, tone_path, arcs_path):
            if os.path.exists(p):
                os.remove(p)


def test_negative_resolves_choices_and_wildcards():
    """the negative runs the same resolution as the positive prompt:
    __wildcards__ pull their line and {a|b} choices pick -- a typed
    choice used to ride to the model with its literal braces"""
    from PerfectLab.perfectlab_studio import _negatives
    neg = _negatives({"negative": {"enabled": True,
                                    "text": "blurry, {low|high} noise, __mood__",
                                    "presets": []}}, 1, 0)
    assert "{" not in neg[0] and "}" not in neg[0], neg[0]
    assert "blurry" in neg[0]
    # disabled or empty stays empty
    assert _negatives({"negative": {"enabled": False, "text": "x"}}, 1, 0) == [""]
    assert _negatives({"negative": {"enabled": True, "text": ""}}, 1, 0) == [""]


def test_reshoot_renders_one_prompt():
    """the dock's re-shoot order rides in the node data as a 1-based
    frame number; the engine answers with exactly that shot, under a
    bumped seed, through the node's real entry point"""
    import json as _json
    state = {
        "_v": 2, "shot": {}, "session": {"count": 3, "reshoot_shot": 2},
        "scene": {"location": "a rooftop cafe"},
    }
    node = perfectlab_studio.PerfectLabStudio()
    prompts, negatives, widths, heights, seeds, metas = node.process(
        _json.dumps(state), "session", 100, 1)
    assert len(prompts) == 1, f"a re-shoot renders one frame, got {len(prompts)}"
    assert metas[0].get("reshoot") is True
    assert seeds[0] > 100, "the re-shoot rolls a fresh seed"
    # the same data without the order renders the whole session
    state["session"]["reshoot_shot"] = 0
    prompts, *_ = node.process(_json.dumps(state), "session", 100, 1)
    assert len(prompts) == 3


@pytest.mark.parametrize("style_mode,prefix", [
    ("natural", "studio portrait"), ("tags", "studio portrait"), ("natural", ""),
])
@pytest.mark.parametrize("fixed_seed", [False, True])
def test_reshoot_replaces_only_its_frame_and_advances_seed(style_mode, prefix, fixed_seed):
    import json

    state = {
        "shot": {"style_mode": style_mode, "main_prompt": prefix},
        "session": {"count": 3, "takes": 2, "fixed_seed": fixed_seed},
    }
    node = perfectlab_studio.PerfectLabStudio()
    original = node.process(json.dumps(state), "session", 100, 1)
    assert len(original[0]) >= 3
    frame = original[5][2]
    state["session"]["reshoot_shot"] = 3
    for attempt in (1, 2):
        state["session"]["reshoot_attempt"] = attempt
        result = node.process(json.dumps(state), "session", 100, 1)
        assert [len(port) for port in result] == [1] * 6
        assert result[0][0] == original[0][2]
        assert result[2][0] == original[2][2]
        assert result[3][0] == original[3][2]
        assert result[4][0] == original[4][2] + attempt
        assert result[5][0]["shot"] == frame["shot"]
        assert result[5][0]["reshoot"] is True


def test_template_duplicate_slots_fill():
    """a custom template may name a slot twice -- both sides replace
    every occurrence, no half-filled copies"""
    state = {
        "_v": 2, "shot": {},
        "session": {"count": 1, "template": "{person} shoots. {scene}. again: {person}"},
        "persona": {"trigger": "", "fields": {"gender": "a young woman"}},
        "scene": {"location": "a rooftop cafe"},
    }
    p = perfectlab_studio._run_session(state, 1, 0, -1)[0][0]
    assert p.count("a young woman") == 2, p
    assert p.count("rooftop cafe") == 1, p
    assert "{" not in p and "}" not in p, p


def test_person_blocks_reweight_per_framing():
    """the engine re-weights the persona blocks for the shot's framing
    (_person_for_shot): a close crop drops the figure, a medium drops
    the skin, a wide keeps only identity and figure, a back pose keeps
    the silhouette story, and a feet macro isolates to identity+skin"""
    import json
    from PerfectLab.shoot_nodes import POSES
    back_idx = POSES.index("back to the camera")
    base = {
        "_v": 2, "shot": {}, "session": {"count": 1},
        "persona": {"trigger": "", "fields": {
            "gender": "a young woman", "figure": ["a curvy hourglass figure"],
            "skin": "porcelain skin", "eyes": "pale blue eyes",
            "signature": ["a tiny beauty mark under one eye"]}},
        "pose": {"poses": {"mode": "all", "set": [], "pin": None}},
        "camera": {"framings": {"mode": "pin", "set": [], "pin": 4},
                   "focus": {"mode": "pin", "set": [], "pin": 0},
                   "formats": {"mode": "pin", "set": [], "pin": 0}},
    }
    # pin 4 = medium shot with a face focus: the skin drops, the figure stays
    p = perfectlab_studio._run_session(dict(base), 1, 0, -1)[0][0]
    assert "porcelain skin" not in p and "hourglass figure" in p, p
    # pin 1 = close-up: the figure drops, the face blocks stay
    b = json.loads(json.dumps(base)); b["camera"]["framings"]["pin"] = 1
    p = perfectlab_studio._run_session(b, 1, 0, -1)[0][0]
    assert "hourglass figure" not in p and "porcelain skin" in p, p
    # pin 11 = wide shot: only identity and figure survive
    b = json.loads(json.dumps(base)); b["camera"]["framings"]["pin"] = 11
    p = perfectlab_studio._run_session(b, 1, 0, -1)[0][0]
    assert "porcelain skin" not in p and "pale blue eyes" not in p, p
    assert "hourglass figure" in p, p
    # a back pose keeps the silhouette story: face blocks drop
    b = json.loads(json.dumps(base)); b["camera"]["framings"]["pin"] = 4
    b["pose"]["poses"] = {"mode": "pin", "set": [], "pin": back_idx}
    p = perfectlab_studio._run_session(b, 1, 0, -1)[0][0]
    assert "porcelain skin" not in p and "pale blue eyes" not in p, p
    assert "hourglass figure" in p, p
    # a feet macro on a close crop isolates to identity and skin
    b = json.loads(json.dumps(base)); b["camera"]["framings"]["pin"] = 1
    b["camera"]["focus"] = {"mode": "pin", "set": [], "pin": 8}
    p = perfectlab_studio._run_session(b, 1, 0, -1)[0][0]
    assert "porcelain skin" in p and "hourglass figure" not in p, p
    assert "pale blue eyes" not in p and "beauty mark" not in p, p


def test_tags_mode_part_order():
    """SDXL tags read person, look, scene, light, style, then POSES and
    EXPRESSIONS, then the framing and the focus -- the engine's order,
    pinned so the preview never re-shuffles it"""
    state = {
        "_v": 2, "shot": {"style_mode": "tags"},
        "session": {"count": 1},
        "persona": {"trigger": "", "fields": {"gender": "a young woman"}},
        "scene": {"location": "a plain city crosswalk", "weather": "light rain"},
        "light": {"setup": "hard midday sun"},
        "style": {"grade": "cinematic teal and orange grade"},
        "pose": {"poses": {"mode": "pin", "set": [], "pin": 3}},
        "expression": {"expressions": {"mode": "pin", "set": [], "pin": 2}},
        "camera": {"framings": {"mode": "pin", "set": [], "pin": 14},
                   "focus": {"mode": "pin", "set": [], "pin": 4},
                   "formats": {"mode": "pin", "set": [], "pin": 0}},
    }
    p = perfectlab_studio._run_session(state, 1, 0, -1)[0][0]
    parts = [x.strip() for x in p.split(",")]
    i_pose = parts.index("walking toward the camera")
    i_expr = parts.index("biting her lower lip")   # its comma splits the phrase
    i_fram = parts.index("extreme wide establishing shot")
    i_focus = parts.index("full figure")
    assert i_pose < i_expr < i_fram < i_focus, f"tags order drifted: {p!r}"
    # tags carry no leading articles
    assert not any(x.startswith(("a ", "an ", "the ")) for x in parts), p


def test_subject_weave_parity_js():
    """the expression weaves onto the persona's lead clause in three
    shapes (an article takes 'with', a participle appends, a bare
    absolute takes commas) -- both sides must agree on every shape,
    with and without a tail after the person's first comma"""
    import json
    from PerfectLab.series_nodes import _subject_weave
    repo = ROOT
    lib_url = "file:///" + os.path.join(repo, "web", "perfectlab_lib.js").replace("\\", "/")
    pairs = [
        ["a young woman", "a teasing wink with the tongue out"],
        ["a young woman, long platinum waves, honey blonde", "a soft direct gaze"],
        ["a young woman", "laughing out loud, wide open mouth, crinkled joyful eyes"],
        ["a young woman", "smiling softly"],
        ["a young woman, a slender figure", "a calm read"],
        ["a mature man", "whispering something to the camera"],
        ["a young woman", "an easy grin"],
    ]
    code = ("import { subjectWeave } from '" + lib_url + "';\n" +
            "const pairs = " + json.dumps(pairs) + ";\n" +
            "console.log(JSON.stringify(pairs.map(([p, e]) => subjectWeave(p, e))));")
    r = subprocess.run(["node", "--input-type=module", "-e", code],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    js = json.loads(r.stdout)
    for (person, expr), js_text in zip(pairs, js):
        assert js_text == _subject_weave(person, expr), \
            f"weave drift: ({person!r}, {expr!r})"


def test_auto_trim_drops_low_priority_slots():
    """over the limit the guard drops lighting first, then placement,
    then style, and recomposes; 'off' never trims"""
    rich = {
        "_v": 2, "shot": {}, "session": {"count": 1, "token_limit": "SDXL · 75"},
        "persona": {"trigger": "", "fields": {
            "gender": "a young woman", "hair": "long platinum waves",
            "hair_color": "honey blonde", "eyes": "pale blue eyes",
            "makeup": ["bold red lipstick", "heavy black winged eyeliner"],
            "skin": "porcelain skin", "figure": "a curvy hourglass figure"}},
        "scene": {"location": "a rooftop cafe", "weather": "light rain",
                  "details": "string lights over the railing, a distant skyline"},
        "light": {"setup": "hard midday sun with crisp deep shadows"},
        "style": {"grade": "cinematic teal and orange grade"},
    }
    p75 = perfectlab_studio._run_session(rich, 1, 0, -1)[0][0]
    assert "midday sun" not in p75, "lighting must drop first when over budget"
    assert "centered in frame" not in p75, "placement drops next"
    assert "teal and orange" not in p75, "style drops last"
    assert "rooftop cafe" in p75, "the scene never drops"
    rich["session"]["token_limit"] = "off"
    p_off = perfectlab_studio._run_session(rich, 1, 0, -1)[0][0]
    assert "midday sun" in p_off
    rich["session"]["token_limit"] = "Z-Image / Turbo · 400"
    p400 = perfectlab_studio._run_session(rich, 1, 0, -1)[0][0]
    assert "midday sun" in p400, "a rich single shot fits 400 tokens"


def test_arc_sequence_parity_js():
    """the arc's expression route and its per-shot energies must match
    between the engine and the preview, for every arc and every length"""
    import json
    from PerfectLab.shoot_nodes import arc_seq, arc_levels
    repo = ROOT
    lib_url = "file:///" + os.path.join(repo, "web", "perfectlab_lib.js").replace("\\", "/")
    names = sorted(arc_seq.__globals__.get("ARCS", arc_seq.__globals__.get("ARC_LIB"))
                   or arc_seq.__globals__["_arc_tables"]()[0])
    cases = [[n, c] for n in names for c in (1, 2, 5, 6, 12)]
    code = ("import { arcSeq, arcLevels } from '" + lib_url + "';\n" +
            "const cases = " + json.dumps(cases) + ";\n" +
            "console.log(JSON.stringify(cases.map(([n, c]) => [arcSeq(n, c), arcLevels(n, c)])));")
    r = subprocess.run(["node", "--input-type=module", "-e", code],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stderr
    js = json.loads(r.stdout)
    for (name, count), (js_seq, js_levels) in zip(cases, js):
        py_seq, py_levels = arc_seq(name, count), arc_levels(name, count)
        assert list(js_seq) == list(py_seq), f"arcSeq drift {name}/{count}"
        assert [round(x, 6) for x in js_levels] == [round(x, 6) for x in py_levels], \
            f"arcLevels drift {name}/{count}"


if __name__ == "__main__":
    sys.exit(pytest.main([__file__, "-q"]))
