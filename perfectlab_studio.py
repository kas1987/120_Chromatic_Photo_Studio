"""PerfectLab Studio: one node, the whole photoshoot.

A single photoshoot prompt builder. The panel switches each layer section
on or off and flips between SINGLE SHOT and SESSION mode; every choice is
written into one config (schema v2). Each section maps to a library
composer, and a single shot is a session of one, so walks, arcs, takes and
re-shoot continuity behave identically in both modes.

Sections (config keys, all optional; config.off lists disabled ones):
    persona     -- person_node state: trigger, fields{...}, signature_text
    look        -- wardrobe_node state: looks[{top,bottom,footwear,...}]
    scene       -- look_nodes scene state: location, weather, details
    light       -- look_nodes light state: setup or hour
    style       -- look_nodes style state: grade, film, palette, details
    pose        -- shoot_nodes state: poses {mode,set,pin} (+custom)
    expression  -- shoot_nodes state: arc, or expressions {mode,set,pin}
    camera      -- shoot_nodes state: framings/focus/formats + framing_order
    shot        -- single-shot extras: main_prompt, template, quality_line
    session     -- count, template, quality_line, token_limit, look_rotation,
                   takes, takes_arc, mood_subject, pose_arc, place_arc,
                   crop_arc, focus_arc, reshoot_shot
    negative    -- {enabled, text}
    off         -- ["light", ...] sections switched off in the panel
"""

import json
import os
import re

from .person_node import compose_blocks, BLOCK_ORDER
from .wardrobe_node import looks_from_state
from .look_nodes import PerfectLabScene, PerfectLabLight, PerfectLabStyle
from .shoot_nodes import (PerfectLabPose, PerfectLabExpression, PerfectLabCamera,
                          _fnv)
from .shoot_nodes import PerfectLabPose, PerfectLabExpression, PerfectLabCamera, _fnv
from .series_nodes import PerfectLabSeries, DEFAULT_TEMPLATE
from .prompt_assistant import PerfectLabAssistant

CONFIG_VERSION = 2

SECTIONS = ("persona", "look", "scene", "light", "style", "pose", "expression", "camera")
SECTIONS = (
    "persona",
    "look",
    "scene",
    "light",
    "style",
    "pose",
    "expression",
    "camera",
)


def read_config(node_data):
    try:
        config = json.loads(node_data) if node_data else {}
    except (ValueError, TypeError):
        config = {}
    return config if isinstance(config, dict) else {}


def _section(config, key):
    """the section's state, or None when it is absent or switched off"""
    off = config.get("off")
    if isinstance(off, list) and key in off:
        return None
    state = config.get(key)
    return state if isinstance(state, dict) and state else None


def compose_slots(config, count, seed):
    """(slots dict, custom count override) -- slot strings for the session
    machinery, straight out of the proven composers"""
    slots = {}

    persona = _section(config, "persona")
    if persona is not None:
        blocks = compose_blocks(dict(persona))
        if blocks:
            slots["person"] = ", ".join(blocks[k] for k in BLOCK_ORDER if k in blocks)
            slots["persona_data"] = json.dumps(
                {"blocks": blocks, "trigger": persona.get("trigger", "")},
                ensure_ascii=False,
            )

    look = _section(config, "look")
    if look is not None:
        texts = [l["text"] for l in looks_from_state(dict(look))]
        # compose_look leads with "wearing", but the template's outfit slot
        # already carries it -- strip the duplicate
        texts = [
            t[8:].strip() if t.lower().startswith("wearing ") else t for t in texts
        ]
        if texts:
            slots["wardrobe"] = "\n".join(texts)

    # the light sub rides inside the SCENE section in the studio panel:
    # a scene switched off by its rail dot takes its light with it
    off = config.get("off")
    scene_off = isinstance(off, list) and "scene" in off
    for key, builder in (
        ("scene", PerfectLabScene),
        ("light", PerfectLabLight),
        ("style", PerfectLabStyle),
    ):
        state = None if (key == "light" and scene_off) else _section(config, key)
        if state is not None:
            text = builder().build(json.dumps(state, ensure_ascii=False))[0]
            # props ride the scene line: "the setting is X, with a bouquet"
            if key == "scene":
                props = [
                    str(x).strip() for x in (state.get("props") or []) if str(x).strip()
                ]
                if props:
                    clause = (
                        props[0]
                        if len(props) == 1
                        else ", ".join(props[:-1]) + " and " + props[-1]
                    )
                    text = (
                        (text + ", with " + clause).strip()
                        if text
                        else "with " + clause
                    )
            if text:
                slots[key] = text

    pose = _section(config, "pose")
    if pose is not None:
        slots["poses"] = PerfectLabPose().build(
            json.dumps(pose, ensure_ascii=False), count, seed
        )[0]

    expression = _section(config, "expression")
    if expression is not None:
        exprs, levels = PerfectLabExpression().build(
            json.dumps(expression, ensure_ascii=False), count, seed
        )
        slots["expressions"] = exprs
        # a picked arc carries real energies; a flat walk keeps a neutral 0.5
        vals = [v for v in (levels or []) if isinstance(v, (int, float))]
        slots["arc_level"] = vals if vals and set(vals) != {0.5} else None

    camera = _section(config, "camera")
    if camera is not None:
        framings, focus, formats = PerfectLabCamera().build(
            json.dumps(camera, ensure_ascii=False), count, seed
        )
        slots["framings"] = framings
        slots["focus"] = focus
        slots["formats"] = formats
        lens = (camera.get("lens") or "").strip()
        composition = (camera.get("composition") or "").strip()
        for line in (lens, composition):
            if line:
                slots["style"] = ((slots.get("style") or "") + ", " + line).strip(", ")

    return slots


# SDXL tags carry no leading articles: strip one off the start of every
# comma segment (and after a "with" bridge), the user's own lines untouched
_TAG_ARTICLE_RE = re.compile(
    r"(?i)(^|,\s*|\)\s+|\blayered with\s+|\bwith\s+)(a|an|the)\s+"
)


def _run_session(config, count, seed, shot_pick):
    """the shared engine: one call into the proven session machinery"""
    session = config.get("session") if isinstance(config.get("session"), dict) else {}
    shot = config.get("shot") if isinstance(config.get("shot"), dict) else {}
    single = count == 1 and not session.get("count")
    template = (
        shot.get("template") or session.get("template") or DEFAULT_TEMPLATE
    ).strip()
    # the quality tail rides only when the user sets it; the shipped
    # panel has no field for it, so a fresh session carries no stock words
    quality = (shot.get("quality_line") or session.get("quality_line") or "").strip()
    slots = compose_slots(config, count, seed)
    main = (shot.get("main_prompt") or "").strip()
    custom = (shot.get("custom") or "").strip()

    def _picked(sel):
        """a selection the USER made: a pin, or a non-empty multi set.
        Mode 'all' with nothing picked is the walk default, not a pick --
        the walk pools are always non-empty, so they must never count
        toward 'is this session blank'"""
        if not isinstance(sel, dict):
            return False
        if sel.get("mode") == "pin":
            return sel.get("pin") is not None
        if sel.get("mode") == "multi":
            return bool(sel.get("set"))
        return False

    def _fmt_picked(cam):
        # formats default to pin 0, "follows framing" -- a no-op, not a
        # pick; only a real format choice counts
        sel = cam.get("formats") or {}
        if sel.get("mode") == "multi":
            return bool(sel.get("set"))
        if sel.get("mode") == "pin":
            try:
                return int(sel.get("pin")) != 0
            except (TypeError, ValueError):
                return False
        return False

    # a blank session composes nothing: no picks anywhere and no own
    # lines means no walk-in words either -- a full reset renders an
    # empty prompt and the panel's LIVE TEXT shows exactly that. Any
    # single pick (or a typed line) switches the full machinery back
    # on, placement rotation and quality line included. The pick-driven
    # slots (person, wardrobe, scene, light, style) are empty when
    # nothing is picked; the walked lists are tested as PICKS, not as
    # the pools the walk fills
    pose_sec = _section(config, "pose") or {}
    expr_sec = _section(config, "expression") or {}
    cam_sec = _section(config, "camera") or {}
    content = [main, custom,
               slots.get("person"), slots.get("wardrobe"), slots.get("scene"),
               slots.get("light"), slots.get("style"),
               _picked(pose_sec.get("poses")),
               (expr_sec.get("arc") or "").strip()
               or _picked(expr_sec.get("expressions")),
               _picked(cam_sec.get("framings")),
               _picked(cam_sec.get("focus")),
               _fmt_picked(cam_sec)]
    content = [
        main,
        custom,
        slots.get("person"),
        slots.get("wardrobe"),
        slots.get("scene"),
        slots.get("light"),
        slots.get("style"),
        _picked(pose_sec.get("poses")),
        (expr_sec.get("arc") or "").strip() or _picked(expr_sec.get("expressions")),
        _picked(cam_sec.get("framings")),
        _picked(cam_sec.get("focus")),
        _fmt_picked(cam_sec),
    ]
    if not any(content):
        from .series_nodes import TIER_RATIOS, _ratio_size

        w, h = _ratio_size(TIER_RATIOS["medium"])
        indices = [shot_pick] if 0 <= shot_pick < count else range(count)
        seeds = [int(seed) if session.get("fixed_seed") else (int(seed) + i) % (1 << 64)
                 for i in indices]
        metas = [{"node": "studio", "shot": i + 1, "seed": s}
                 for i, s in zip(indices, seeds)]
        seeds = [
            int(seed) if session.get("fixed_seed") else (int(seed) + i) % (1 << 64)
            for i in indices
        ]
        metas = [
            {"node": "studio", "shot": i + 1, "seed": s} for i, s in zip(indices, seeds)
        ]
        return ([""] * len(seeds), [w] * len(seeds), [h] * len(seeds), seeds, metas)
    # SDXL tag mode: per-shot substitution. Every multi-select feeds ONE
    # value per frame, rotating across the session -- the same walk
    # semantics the natural mode has, in tag form. The frame's size comes
    # from its own format pin or its framing tier.
    if (shot.get("style_mode") or "natural") == "tags":
        from .series_nodes import TIERS, TIER_RATIOS, _ratio_size

        looks = [t for t in str(slots.get("wardrobe") or "").split("\n") if t.strip()]
        poses_l = list(slots.get("poses") or [])
        exprs_l = list(slots.get("expressions") or [])
        frams_l = list(slots.get("framings") or [])
        focus_l = list(slots.get("focus") or [])
        # "follows framing" is not a ratio: drop it and let the framing's
        # tier size the frame, exactly as the natural mode does
        fmts_l = [f for f in (slots.get("formats") or []) if f != "follows framing"]
        pick = lambda seq, i: str(seq[i % len(seq)]).strip() if seq else ""
        prompts, widths, heights, seeds, metas = [], [], [], [], []
        indices = [shot_pick] if 0 <= shot_pick < count else range(count)
        for i in indices:
            parts = [slots.get("person"),
                     pick(looks, i).replace("wearing ", ""),
                     slots.get("scene"), slots.get("light"), slots.get("style"),
                     pick(poses_l, i), pick(exprs_l, i), pick(frams_l, i), pick(focus_l, i)]
            prompt = ", ".join(str(x).strip().replace("the setting is ", "")
                               for x in parts if x and str(x).strip())
            parts = [
                slots.get("person"),
                pick(looks, i).replace("wearing ", ""),
                slots.get("scene"),
                slots.get("light"),
                slots.get("style"),
                pick(poses_l, i),
                pick(exprs_l, i),
                pick(frams_l, i),
                pick(focus_l, i),
            ]
            prompt = ", ".join(
                str(x).strip().replace("the setting is ", "")
                for x in parts
                if x and str(x).strip()
            )
            # tags read cleaner without a leading article on each segment
            prompt = _TAG_ARTICLE_RE.sub(r"\1", prompt)
            if main:
                prompt = f"{main}, {prompt}"
            if custom:
                prompt = f"{prompt}, {custom}"
            prompts.append(prompt)
            if fmts_l:
                w, h = _ratio_size(fmts_l[i % len(fmts_l)])
            else:
                tier = TIERS.get(pick(frams_l, i), "medium")
                w, h = _ratio_size(TIER_RATIOS[tier])
            widths.append(w)
            heights.append(h)
            seeds.append(
                int(seed) if session.get("fixed_seed") else (int(seed) + i) % (1 << 64)
            )
            metas.append(
                {
                    "node": "studio",
                    "mode": "sdxl tags",
                    "shot": i + 1,
                    "seed": seeds[-1],
                }
            )
        # the same resolution the natural mode runs: __wildcards__ pull
        # their line and {a|b} choices pick their alternative, from the
        # shot's own seed -- a typed __name__ works in tag mode too, the
        # way the panel's own hint promises and the way its preview reads
        prompts = [
            resolve_choices(resolve_wildcards(p, s), s) for p, s in zip(prompts, seeds)
        ]
        return prompts, widths, heights, seeds, metas
    prompts, widths, heights, seeds, metas = PerfectLabSeries().process(
        count,
        int(seed),
        template,
        quality,
        _resolve_token_limit(session, single),
        session.get("look_rotation", "blocks"),
        True,
        shot_pick,
        int(session.get("takes", 1) or 1),
        bool(session.get("takes_arc")),
        bool(session.get("mood_subject")),
        bool(session.get("pose_arc")),
        bool(session.get("place_arc")),
        bool(session.get("crop_arc")),
        bool(session.get("focus_arc")),
        bool(session.get("fixed_seed")),
        person=slots.get("person"),
        persona_data=slots.get("persona_data"),
        wardrobe=slots.get("wardrobe"),
        scene=slots.get("scene"),
        light=slots.get("light"),
        style=slots.get("style"),
        poses=slots.get("poses"),
        expressions=slots.get("expressions"),
        arc_level=slots.get("arc_level"),
        framings=slots.get("framings"),
        focus=slots.get("focus"),
        formats=slots.get("formats"),
    )
    metas = [json.loads(m) if isinstance(m, str) else m for m in metas]
    # the trigger / prefix line rides in front, the custom additions ride
    # behind every composed shot
    if main:
        prompts = [f"{main}\n\n{p}" if p else main for p in prompts]
    if custom:
        prompts = [f"{p}\n\n{custom}" if p else custom for p in prompts]
    prompts = [
        resolve_choices(resolve_wildcards(p, s), s) for p, s in zip(prompts, seeds)
    ]
    return prompts, widths, heights, seeds, metas


_CHOICE_RE = re.compile(r"\{([^{}]+)\}")
_WC_RE = re.compile(r"__([A-Za-z0-9_-]+)__")

# wildcard files: __name__ in any text pulls a line from
# web/wildcards/name.txt next to the engine; re-read when the file changes
_WC_PKG_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "web", "wildcards")
_WC_PKG_DIR = os.path.join(
    os.path.dirname(os.path.abspath(__file__)), "web", "wildcards"
)


def _user_wildcards_dirs():
    """the user's wildcard folders, userdata path first.

    The panel writes through the userdata route. The older
    user/default/perfectlab_wildcards folder is a read-only fallback:
    a file that exists only there is still read, and a file in userdata
    wins when both exist. The first existing FILE wins, so an empty
    folder never hides a file in a later folder."""
    cands = []
    try:
        import folder_paths

        root = folder_paths.get_user_directory()
        cands += [os.path.join(root, "default", "userdata", "perfectlab_wildcards"),
                  os.path.join(root, "default", "perfectlab_wildcards")]
        cands += [
            os.path.join(root, "default", "userdata", "perfectlab_wildcards"),
            os.path.join(root, "default", "perfectlab_wildcards"),
        ]
    except Exception:
        pass
    here = os.path.dirname(os.path.realpath(__file__))
    for _ in range(5):
        here = os.path.dirname(here)
        for cand in ("user/default/userdata", "user/default"):
            cands.append(os.path.join(here, cand, "perfectlab_wildcards"))
    return cands


_WC_CACHE = {}  # name -> (mtime, lines)


def _wc_lines(name):
    """a wildcard's lines: the user's own file (the panel's manager) wins,
    the bundled starters ride with the package. Comments skip, re-read on
    change. The FIRST candidate whose file exists wins -- an empty legacy
    folder must not shadow the live one."""
    safe = re.sub(r"[^A-Za-z0-9_\-]", "", name)
    if not safe:
        return None
    paths = [os.path.join(d, safe + ".txt") for d in _user_wildcards_dirs()]
    paths.append(os.path.join(_WC_PKG_DIR, safe + ".txt"))
    for path in paths:
        try:
            mtime = os.path.getmtime(path)
        except OSError:
            continue
        cached = _WC_CACHE.get(path)
        if cached and cached[0] == mtime:
            return cached[1]
        try:
            with open(path, encoding="utf-8") as f:
                lines = [
                    l.strip() for l in f if l.strip() and not l.strip().startswith("#")
                ]
        except OSError:
            continue
        _WC_CACHE[path] = (mtime, lines)
        return lines
    return None


def resolve_wildcards(text, seed):
    """__filename__ tokens resolve to a line of web/wildcards/filename.txt,
    picked from the shot's seed with the same FNV the JS mirror runs.
    An unknown file leaves the token as-is -- the panel linter flags it."""
    text = str(text)
    if "__" not in text:
        return text

    def pick(m):
        lines = _wc_lines(m.group(1))
        if not lines:
            return m.group(0)
        return lines[_fnv("{}|__{}__|wc".format(seed, m.group(1))) % len(lines)]

    return _WC_RE.sub(pick, text)


def resolve_choices(text, seed, salt=0):
    """{a|b|c} inline choices resolved from the shot's own seed.

    Nested braces go inside-out; the pick is deterministic per
    (seed, content, occurrence), so a take re-renders identically."""
    text = str(text)
    if "{" not in text:
        return text
    seen = [0]

    def pick(m):
        parts = [p.strip() for p in m.group(1).split("|") if p.strip()]
        if len(parts) <= 1:
            return m.group(1)
        seen[0] += 1
        return parts[
            _fnv("{}|{}|{}|{}".format(seed, m.group(1), salt, seen[0])) % len(parts)
        ]

    prev = None
    while prev != text:
        prev = text
        text = _CHOICE_RE.sub(pick, text)
    return text


_MODEL_PROFILE_BUDGETS = {
    "z_image": 400,
    "flux": 512,
    "krea2": 512,
    "qwen": 1024,
    "sdxl": 75,
    "off": 0,
}

_WHOLE_BUILDS = frozenset(
    {
        "a very slim figure",
        "a slender figure",
        "a lean toned figure",
        "an average build",
        "an athletic figure",
        "a curvy hourglass figure",
        "a full curvy figure",
        "a plus-size figure",
    }
)

_OPPOSED_BODY_PAIRS = (
    ("a large bust", "a small bust"),
    ("wide hips", "narrow hips"),
    ("a big round butt", "a flat butt"),
    ("thin arms", "muscular arms"),
    ("a flat toned stomach", "a soft round belly"),
    ("broad shoulders", "narrow shoulders"),
    ("a petite build", "a tall statuesque build"),
)


_SESSION_SHOT_MAX = 100


def _clamp_session_count(value: object, *, default: int = 6) -> int:
    try:
        count = int(value)
    except (TypeError, ValueError):
        count = default
    return max(1, min(_SESSION_SHOT_MAX, count))


def _resolve_token_limit(session: dict, single: bool) -> str:
    """Resolve structured model_profile / token_budget with legacy token_limit fallback."""
    profile_id = str(session.get("model_profile") or "").strip()
    if profile_id == "custom":
        try:
            budget = max(0, int(session.get("token_budget") or 0))
        except (TypeError, ValueError):
            budget = 0
        return f"Custom · {budget}" if budget else "off"
    if profile_id in _MODEL_PROFILE_BUDGETS:
        budget = _MODEL_PROFILE_BUDGETS[profile_id]
        return f"{profile_id} · {budget}" if budget else "off"
    explicit = session.get("token_limit")
    if isinstance(explicit, str) and explicit.strip():
        return explicit.strip()
    return "off" if single else "512"


def lint(
    config: dict, prompts: list[str], metas: list[dict], single: bool = False
) -> list[dict[str, str]]:
    """Return structured Adherence Lint issues for a composed Session."""
    from .series_nodes import FACE_FOCUS, TEMPLATE_KEYS, TIERS, TIER_FORMATS, _limit_of
    from .shoot_nodes import FOCUS, FORMATS, FRAMINGS, POSES

    issues: list[dict[str, str]] = []
    session = config.get("session") if isinstance(config.get("session"), dict) else {}
    shot = _section(config, "shot")
    scene = _section(config, "scene")
    persona = _section(config, "persona")
    look = _section(config, "look")
    camera = _section(config, "camera")
    pose_sec = _section(config, "pose")
    negative = _section(config, "negative")

    # 1. Custom line length (>300 chars)
    own_max = 300
    own_lines: list[tuple[str, object]] = []
    if shot is not None:
        own_lines.extend([
            ("main prompt", shot.get("main_prompt")),
            ("own prompt additions", shot.get("custom")),
        ])
    if scene is not None:
        own_lines.append(("scene line", scene.get("details")))
    look_list = (look or {}).get("looks") or [] if look is not None else []
    for idx, lk in enumerate(look_list):
        if not isinstance(lk, dict):
            continue
        for k, v in lk.items():
            if (
                isinstance(v, str)
                and not k.endswith("_color")
                and not k.endswith("_material")
                and k not in ("name", "base", "lingerie")
                and len(v) > own_max
            ):
                own_lines.append((f"look {idx + 1} {k.split('_')[0]}", v))
    for where, line in own_lines:
        if isinstance(line, str) and len(line) > own_max:
            issues.append(
                {
                    "t": "ownline",
                    "d": f"{where} is {len(line)} characters -- over the {own_max} the model still reads as one intent. Split it or trim.",
                }
            )

    # 2. Token budget + auto-trim disclosure
    limit_str = _resolve_token_limit(session, single)
    budget = _limit_of(limit_str)
    trimmed_slots: list[str] = []
    for m in metas or []:
        if isinstance(m, dict):
            for slot in m.get("trimmed") or []:
                if slot not in trimmed_slots:
                    trimmed_slots.append(slot)
    if trimmed_slots:
        issues.append(
            {
                "t": "trimmed",
                "d": f"Over {budget} token budget: auto-trimmed {', '.join(trimmed_slots)}.",
            }
        )
    first_prompt = prompts[0] if prompts else ""
    first_tokens = max(1, round(len(first_prompt) / 3.6)) if first_prompt.strip() else 0
    if budget and first_tokens > budget:
        issues.append(
            {
                "t": "tokens",
                "d": f"{first_tokens} tokens -- over the {budget} token budget. Trim picks, or the engine's guard drops slots.",
            }
        )

    # 3. Duplicate clauses on first prompt
    seen: set[str] = set()
    for part in first_prompt.split(","):
        k = part.lower().replace(".", "").replace(",", "").strip()
        if len(k) < 4 or ":" in k or "\n" in k:
            continue
        if k in seen:
            issues.append(
                {"t": "duplicate", "d": f'"{k}" appears twice in the prompt.'}
            )
        seen.add(k)

    # 4. Unresolved braces / wildcards across all shots
    for idx, text in enumerate(prompts, start=1):
        if text.count("{") != text.count("}"):
            issues.append(
                {
                    "t": "braces",
                    "d": f"Shot {idx}: unbalanced {{ }} in the prompt -- a choice or wildcard never resolved.",
                }
            )
            break
    for idx, text in enumerate(prompts, start=1):
        m = _WC_RE.search(text)
        if m:
            issues.append(
                {
                    "t": "wildcard",
                    "d": f"Shot {idx}: __{m.group(1)}__ has no file in web/wildcards/ -- the token goes to the model as-is.",
                }
            )
            break

    # 5. Custom template validation
    tmpl_str = str(session.get("template") or "").strip()
    if tmpl_str:
        unknown = [
            m
            for m in re.findall(r"\{[a-z_]+\}", tmpl_str)
            if m[1:-1] not in TEMPLATE_KEYS
        ]
        if unknown:
            issues.append(
                {
                    "t": "template",
                    "d": f'"{unknown[0][1:-1]}" is not a template slot -- the bare word leaks into the prompt.',
                }
            )
        if "{person}" not in tmpl_str:
            issues.append(
                {
                    "t": "template",
                    "d": "The template has no {person} slot -- the persona never reaches the prompt.",
                }
            )

    # 6. Framing / focus / pose / format conflicts
    def _resolve_list(sel, lib):
        if not isinstance(sel, dict):
            return []
        idxs = [sel.get("pin")] if sel.get("mode") == "pin" else (sel.get("set") or [])
        return [lib[i] for i in idxs if isinstance(i, int) and 0 <= i < len(lib)]

    camera_sel = camera or {}
    pose_sel = pose_sec or {}
    picked_frames = _resolve_list(camera_sel.get("framings"), FRAMINGS) if camera is not None else []
    picked_focus = _resolve_list(camera_sel.get("focus"), FOCUS) if camera is not None else []
    picked_poses = _resolve_list(pose_sel.get("poses"), POSES) if pose_sec is not None else []
    face_focus = [f for f in picked_focus if f in FACE_FOCUS]
    if face_focus and any(TIERS.get(f) == "figure" for f in picked_frames):
        issues.append(
            {
                "t": "conflict",
                "d": f'a face focus like "{face_focus[0]}" does not survive figure crops -- the engine swaps it to the full figure there.',
            }
        )
    back_pose = next((p for p in picked_poses if "back to the camera" in p), None)
    if face_focus and back_pose:
        issues.append(
            {
                "t": "conflict",
                "d": f'"{back_pose}" turns a face focus into the silhouette.',
            }
        )
    if (
        camera is not None
        and picked_frames
        and (camera_sel.get("formats") or {}).get("mode") != "pin"
    ):
        fmt_set = [
            f
            for f in _resolve_list(camera_sel.get("formats"), FORMATS)
            if f != "follows framing"
        ]
        allowed = {
            fmt for f in picked_frames for fmt in TIER_FORMATS.get(TIERS.get(f, ""), ())
        }
        doomed = [f for f in fmt_set if f not in allowed]
        if doomed:
            issues.append(
                {
                    "t": "conflict",
                    "d": f'{", ".join(doomed)} drops out of the format walk on crops it contradicts -- pin it if you insist.',
                }
            )

    # 7. Multi-select adherence density & semantic conflicts
    as_list = lambda v: list(v) if isinstance(v, list) else ([v] if v else [])
    if persona is not None:
        fields = persona.get("fields") if isinstance(persona.get("fields"), dict) else {}
        fig = as_list(fields.get("figure"))
        mk = as_list(fields.get("makeup"))
        sig = as_list(fields.get("signature"))
        if len(fig) > 3:
            issues.append(
                {
                    "t": "density",
                    "d": f"Figure has {len(fig)} picks (>3) -- models often drop or blend excess body traits.",
                }
            )
        if len(mk) > 4:
            issues.append(
                {
                    "t": "density",
                    "d": f"Makeup has {len(mk)} picks (>4) -- stacked eye/lip/cheek tags dilute adherence.",
                }
            )
        if len(sig) > 3:
            issues.append(
                {
                    "t": "density",
                    "d": f"Signature has {len(sig)} picks (>3) -- too many distinct marks crowd {{person}}.",
                }
            )
        whole_builds = [b for b in fig if b in _WHOLE_BUILDS]
        if len(whole_builds) > 1:
            issues.append(
                {
                    "t": "conflict",
                    "d": f"Conflicting builds in Figure: {' vs '.join(whole_builds)} — pick one base build.",
                }
            )
        for a, b in _OPPOSED_BODY_PAIRS:
            if a in fig and b in fig:
                issues.append(
                    {"t": "conflict", "d": f'Opposing Figure traits: "{a}" vs "{b}".'}
                )
        if "a no-makeup natural look" in mk and len(mk) > 1:
            issues.append(
                {
                    "t": "conflict",
                    "d": f'"no-makeup natural look" conflicts with {len(mk) - 1} other makeup pick(s).',
                }
            )
    if look is not None:
        for idx, lk in enumerate(look_list):
            if isinstance(lk, dict):
                acc = as_list(lk.get("accessories"))
                if len(acc) > 4:
                    issues.append(
                        {
                            "t": "density",
                            "d": f"Look {idx + 1} has {len(acc)} accessories (>4) -- excess items risk being ignored.",
                        }
                    )
    if scene is not None:
        props = as_list(scene.get("props"))
        if len(props) > 4:
            issues.append(
                {
                    "t": "density",
                    "d": f"Scene has {len(props)} props (>4) -- props compete for attention in {{scene}}.",
                }
            )

    # 8. Negative enabled but empty
    if (
        negative is not None
        and negative.get("enabled")
        and not str(negative.get("text") or "").strip()
        and not (negative.get("presets") or [])
    ):
        issues.append(
            {
                "t": "negative",
                "d": "The negative is ON but empty -- pick guards or write a line.",
            }
        )
    return issues


def compose(node_data, mode="session", seed=0, variations=1):
    """One session render. The node and the preview route both call this.

    Pass 1 still uses the person, wardrobe, look, shoot, and series
    builders. Catalogs stay where they are. `text` is the first prompt,
    the same string the queue sends."""
    if not isinstance(node_data, str):
        node_data = json.dumps(node_data if isinstance(node_data, dict) else {})
    try:
        seed = int(seed)
    except (TypeError, ValueError):
        seed = 0
    try:
        variations = int(variations or 1)
    except (TypeError, ValueError):
        variations = 1
    config = read_config(node_data)
    single = mode == "single shot"
    session_cfg = config.get("session") if isinstance(config.get("session"), dict) else {}
    count = (
        _clamp_session_count(variations, default=1)
        if single
        else _clamp_session_count(session_cfg.get("count", 6))
    )
    prompts, widths, heights, seeds, metas = _run_session(config, count, seed, -1)
    shot_pick = -1
    if not single:
        # the dock's "re-shoot this frame" rides in as a 1-based frame
        # number (0 = off): map it to the shot that frame belongs to,
        # then re-render that one shot as a fresh take (a bumped seed
        # keeps the setup's identity but re-rolls its randomness)
        rs = (config.get("session") or {}).get("reshoot_shot")
        try:
            rs = int(rs)
        except (TypeError, ValueError):
            rs = 0
        if 1 <= rs <= len(metas):
            frame = metas[rs - 1]
            shot_pick = max(0, int(frame.get("shot") or rs) - 1)
            session = config.get("session") or {}
            try:
                attempt = max(1, int(session.get("reshoot_attempt", 1)))
            except (TypeError, ValueError):
                attempt = 1
            next_seed = (int(frame.get("seed", seed)) + attempt) % (1 << 64)
            # The composer adds the shot index back to the base seed.
            seed = (
                next_seed
                if session.get("fixed_seed")
                else (next_seed - shot_pick) % (1 << 64)
            )
            prompts, widths, heights, seeds, metas = _run_session(
                config, count, seed, shot_pick
            )
            for meta in metas:
                meta["reshoot"] = True
    for meta in metas:
        meta["node"] = "studio"
        meta["mode"] = mode
    negatives = _negatives(config, len(prompts), int(seed))
    issues = lint(config, list(prompts), metas, single=single)
    return {
        "text": prompts[0] if prompts else "",
        "prompts": list(prompts),
        "negatives": list(negatives),
        "widths": list(widths),
        "heights": list(heights),
        "seeds": [int(item) for item in seeds],
        "metas": metas,
        "issues": issues,
    }


def _negatives(config, n, seed=0):
    neg = config.get("negative") if isinstance(config.get("negative"), dict) else {}
    presets = [str(x).strip() for x in (neg.get("presets") or []) if str(x).strip()]
    custom = (neg.get("text") or "").strip()
    text = ", ".join(presets + ([custom] if custom else []))
    if not neg.get("enabled") or not text:
        return [""] * max(1, n)
    # the same resolution the positive prompt runs: __wildcards__ pull
    # their line and {a|b} choices pick their alternative -- a typed
    # choice used to ride to the model with its literal braces
    text = resolve_choices(resolve_wildcards(text, seed), seed)
    return [PerfectLabAssistant().clean_for_natural_language(text)] * max(1, n)


class PerfectLabStudio:
    """One node for everything: the layer sections toggle in the panel, the
    mode switch picks a single shot or a full session. PROMPT is a list --
    ComfyUI iterates it downstream; wire WIDTH/HEIGHT into the latent."""

    DESCRIPTION = ("The all-in-one PerfectLab node. Sections in the panel -- persona, "
                    "look, scene, light, style, camera, pose, expression -- toggle on and "
                    "off; the mode switch renders a single shot or a whole session with "
                    "the proven walk, arc and take machinery. Fixed-height panel with an "
                    "8-tile preview dock.")
    DESCRIPTION = (
        "The all-in-one PerfectLab node. Sections in the panel -- persona, "
        "look, scene, light, style, camera, pose, expression -- toggle on and "
        "off; the mode switch renders a single shot or a whole session with "
        "the proven walk, arc and take machinery. Fixed-height panel with an "
        "8-tile preview dock."
    )

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                # hidden by JS; carries the whole panel state (schema v2)
                "node_data": ("STRING", {"default": "{}", "multiline": False}),
                "mode": (["single shot", "session"], {"default": "session"}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xffffffffffffffff}),
                "variations": ("INT", {"default": 1, "min": 1, "max": 100,
                                       "tooltip": "Single-shot mode: how many prompt "
                                                  "variations to produce."}),
                "seed": ("INT", {"default": 0, "min": 0, "max": 0xFFFFFFFFFFFFFFFF}),
                "variations": (
                    "INT",
                    {
                        "default": 1,
                        "min": 1,
                        "max": 100,
                        "tooltip": "Single-shot mode: how many prompt "
                        "variations to produce.",
                    },
                ),
            },
        }

    RETURN_TYPES = ("STRING", "STRING", "INT", "INT", "INT", "STRING")
    RETURN_NAMES = ("PROMPT", "NEGATIVE", "WIDTH", "HEIGHT", "SEED", "META")
    OUTPUT_IS_LIST = (True,) * 6
    FUNCTION = "process"
    CATEGORY = "PerfectLab"

    def process(self, node_data, mode="session", seed=0, variations=1):
        result = compose(node_data, mode, seed, variations)
        return (
            result["prompts"],
            result["negatives"],
            result["widths"],
            result["heights"],
            result["seeds"],
            result["metas"],
        )


NODE_CLASS_MAPPINGS = {
    "PerfectLabStudio": PerfectLabStudio,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "PerfectLabStudio": "PerfectLab Studio",
}
