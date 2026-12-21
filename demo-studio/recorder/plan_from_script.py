"""Project an approved demo script (schema v2) into the recorder's plan.json. Standard library only.

build-system demo-studio recorder (kit-only). plan.json is generated, never hand-edited: change the
script, get it re-approved, and run this again. The mapping is references/demo-script-schema.md
"plan.json projection".

Usage (from the project's demo/ folder):
  python <kit>/demo-studio/recorder/plan_from_script.py --script ../docs/demo/<date>-demo-script.md --out plan.json
Before the script is approved (from the project repo; checks the script, prints the estimate, writes nothing):
  python <kit>/demo-studio/recorder/plan_from_script.py --script docs/demo/<date>-demo-script.md --estimate

Fails loudly (exit 2, one line per problem) on: a missing or wrong stamp; section 3 and section 4 ids
that don't match one to one; a section 3 scene with no section 4 sentences; an id that doesn't
lowercase to ^[a-z0-9-]+$; a driver from which no recorder-or-clip decision (and so no clip path) can
be formed; plus structural problems (not UTF-8, missing section, wrong shot-list columns, unparseable
Layout). A storage-state*.json named in section 2 row 4 becomes plan.json storageState.

Section 0's Target length (`m:ss`, `mm:ss` or `<n>s`) becomes plan.json targetSeconds; one that doesn't
parse is a warning and is left out. After writing plan.json it prints a length estimate per scene
(narration at 2.9 words/s, Kokoro af_heart at speed 1.0, plus the compose gaps) and the predicted total
against the target, and warns, without failing, when the total is over the target by more than the
length gate allows (`node run.mjs produce` stops before the take on the measured lengths).
"""
import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

STAMP = '<!-- demo-script-schema: v2 -->'
STORAGE_RE = re.compile(r'storage-state[A-Za-z0-9._-]*\.json')
SHOT_COLUMNS = ['id', 'title', 'seconds', 'visual (route/action/window)', 'narration cue', 'driver',
                'wallet verbs', 'gate assertion', 'retakes', 'take']
CLIP_DRIVERS = {'gfxcapture', 'ddagrab'}
DRIVERS = {'recorder'} | CLIP_DRIVERS
ID_RE = re.compile(r'^[a-z0-9-]+$')
URL_RE = re.compile(r'https?://[^\s|*`<>)]+')
SCENE_RE = re.compile(r'^\*\*([^*]+)\*\*')
LINE_RE = re.compile(r'^\d+\.\s+(.*\S)\s*$')
TARGET_RE = re.compile(r'^(?:(\d{1,2}):([0-5]\d)|(\d+(?:\.\d+)?)\s*s)$')
# Kokoro af_heart at speed 1.0 (measured: 102 words in 35.2 s of audio, about 174 words per minute).
WORDS_PER_SECOND = 2.9


def parse_target(cell):
    """Section 0 Target length as seconds: m:ss, mm:ss or <n>s. None if it doesn't parse."""
    m = TARGET_RE.match(str(cell or '').strip())
    if not m:
        return None
    if m.group(3) is not None:
        value = float(m.group(3))
        return int(value) if value.is_integer() else value
    return int(m.group(1)) * 60 + int(m.group(2))


def gate_allowance(target):
    """How far over the target the predicted length may run before the produce gate stops (produce.mjs gateAllowance)."""
    return max(3.0, 0.03 * target)


def estimate(plan):
    """Predicted scene lengths from word counts: narration at WORDS_PER_SECOND plus compose's gaps
    (0.4 s lead-in, 0.25 s after each sentence, 0.3 s tail); a scene is at least its minSeconds (4 if unset)."""
    rows = []
    for scene in plan['scenes']:
        sentences = scene.get('sentences', [])
        words = sum(len(t.split()) for t in sentences)
        narration = words / WORDS_PER_SECOND + 0.4 + 0.25 * len(sentences) + 0.3
        rows.append({'id': scene['id'], 'words': words, 'sentences': len(sentences), 'narration': narration,
                     'minSeconds': scene.get('minSeconds'), 'seconds': max(float(scene.get('minSeconds') or 4), narration)})
    predicted = sum(r['seconds'] for r in rows)
    target = plan.get('targetSeconds')
    over = target is not None and predicted > target + gate_allowance(target)
    return {'scenes': rows, 'predicted': predicted, 'target': target, 'over': over}


def print_estimate(plan, out=None):
    out = out or sys.stdout
    est = estimate(plan)
    print('Length estimate (narration at 2.9 words/s plus the compose gaps; measured again before the take):', file=out)
    print(f'  {"scene":<14}{"words":>6}{"narration":>11}{"seconds":>9}{"planned":>9}', file=out)
    for r in est['scenes']:
        flag = '  narration longer than the scene\'s seconds' if r['narration'] > float(r['minSeconds'] or 4) else ''
        print(f'  {r["id"]:<14}{r["words"]:>6}{r["narration"]:>10.1f}s{float(r["minSeconds"] or 4):>8.1f}s{r["seconds"]:>8.1f}s{flag}', file=out)
    target = est['target']
    against = f' against a target of {target}s' if target is not None else ' (no target length)'
    print(f'  predicted total {est["predicted"]:.1f}s{against}', file=out)
    if est['over']:
        print(f'WARNING: the predicted length {est["predicted"]:.1f}s is over the target {target}s by '
              f'{est["predicted"] - target:.1f}s (the gate allows {gate_allowance(target):.1f}s). Trim narration '
              'before approving the script, or raise --speed (at most 1.1).', file=out)
    return est


class ScriptError(Exception):
    pass


def clean(cell):
    # Cells may carry markdown emphasis or code ticks (the skeleton italicises placeholders).
    cell = cell.strip()
    while len(cell) >= 2 and cell[0] == cell[-1] and cell[0] in '*_`':
        cell = cell[1:-1].strip()
    return cell


def sections(text):
    found = {}
    current = None
    for line in text.splitlines():
        if line.startswith('## '):
            current = line[3:].split(' ')[0]
            found[current] = []
        elif current is not None:
            found[current].append(line)
    return found


def table(lines):
    rows = [l for l in lines if l.strip().startswith('|')]
    out = []
    for row in rows:
        cells = [c for c in row.strip().strip('|').split('|')]
        out.append([c.strip() for c in cells])
    if len(out) < 2:
        return None, []
    return out[0], [r for r in out[2:]]


def field_table(lines, section):
    header, rows = table(lines)
    if header is None:
        raise ScriptError(f'section {section}: no field | value table')
    return {clean(r[0]): clean(r[1]) if len(r) > 1 else '' for r in rows}


def project(script_path, out_path, warnings=None, write=True):
    raw = Path(script_path).read_bytes()
    try:
        text = raw.decode('utf-8-sig')
    except UnicodeDecodeError:
        raise ScriptError('the script is not UTF-8 (PowerShell 5.1 Out-File and > write UTF-16): '
                          'save it as UTF-8, e.g. Set-Content -Encoding UTF8')
    errors = []
    first = text.splitlines()[0].strip() if text.strip() else ''
    if first != STAMP:
        errors.append(f'line 1 must be the stamp {STAMP} (found: {first[:60] or "empty"})')
        raise ScriptError('\n'.join(errors))
    sec = sections(text)
    for need in ('0', '2', '3', '4', '7'):
        if need not in sec:
            errors.append(f'missing section ## {need}')
    if errors:
        raise ScriptError('\n'.join(errors))

    card = field_table(sec['0'], 0)
    target = parse_target(card.get('Target length'))
    if target is None and warnings is not None:
        warnings.append(f'section 0: Target length {card.get("Target length") or "missing"!r} is not m:ss, mm:ss or <n>s; '
                        'plan.json gets no targetSeconds, so the length gate is off')
    title = card.get('Project', '')
    if not title or title.startswith('<'):
        errors.append('section 0: Project is empty')
    layout_cell = card.get('Layout', '')
    m = re.match(r'^(framed|full)\s*·\s*(\d+)\s*[×x]\s*(\d+)$', layout_cell)
    if not m:
        errors.append(f'section 0: Layout must read "<framed|full> · <W>×<H>", e.g. "framed · 1920×1080" (found: {layout_cell or "missing"})')
        layout, viewport = None, None
    else:
        layout, viewport = m.group(1), {'width': int(m.group(2)), 'height': int(m.group(3))}

    _, pre = table(sec['2'])
    base_url = None
    storage_state = None
    if pre:
        row4 = next((r for r in pre if clean(r[0]) == '4'), None)
        if row4:
            found = [m for c in row4 for m in STORAGE_RE.findall(c)]
            storage_state = found[0] if found else None
        row1 = next((r for r in pre if clean(r[0]) == '1'), None)
        if row1:
            urls = [u for c in row1[2:3] + row1[1:2] for u in URL_RE.findall(c)]
            base_url = urls[0] if urls else None
    if not base_url:
        errors.append('section 2 row 1: no http(s) URL that must respond (it becomes plan.json baseUrl)')

    publish = field_table(sec['7'], 7)
    disclosures_cell = publish.get('Disclosures')
    if disclosures_cell is None:
        errors.append('section 7: Disclosures row is missing')
        disclosures = []
    else:
        disclosures = [d.strip() for d in disclosures_cell.split(';') if d.strip() and d.strip() != 'TBD']

    header, shots = table(sec['3'])
    if header is None or [h.strip() for h in header] != SHOT_COLUMNS:
        raise ScriptError('\n'.join(errors + [f'section 3: shot-list columns must be exactly: {" | ".join(SHOT_COLUMNS)}']))
    scenes = []
    seen = set()
    for row in shots:
        if len(row) != len(SHOT_COLUMNS):
            errors.append(f'section 3: row has {len(row)} cells, needs {len(SHOT_COLUMNS)}: {"|".join(row)[:60]}')
            continue
        cell = dict(zip(SHOT_COLUMNS, (clean(c) for c in row)))
        raw_id = cell['id']
        sid = raw_id.lower()
        if not ID_RE.match(sid):
            errors.append(f'section 3: id {raw_id!r} does not lowercase to ^[a-z0-9-]+$')
            continue
        if sid in seen:
            errors.append(f'section 3: id {raw_id!r} appears twice')
            continue
        seen.add(sid)
        scene = {'id': sid}
        if cell['title'] and cell['title'] not in ('—', '-', 'N/A'):
            scene['title'] = cell['title']
        try:
            scene['minSeconds'] = float(cell['seconds'])
            if scene['minSeconds'].is_integer():
                scene['minSeconds'] = int(scene['minSeconds'])
        except ValueError:
            errors.append(f'section 3: {raw_id} seconds {cell["seconds"]!r} is not a number')
        retakes = cell['retakes']
        if retakes in ('', '—', '-', 'N/A'):
            scene['retakes'] = 3
        elif retakes.isdigit() and int(retakes) >= 1:
            scene['retakes'] = int(retakes)
        else:
            errors.append(f'section 3: {raw_id} retakes {retakes!r} is not a whole number >= 1')
        driver = cell['driver'].lower()
        if driver not in DRIVERS:
            errors.append(f'section 3: {raw_id} driver {cell["driver"]!r} is not recorder, gfxcapture or ddagrab, so no clip path can be formed')
        elif driver in CLIP_DRIVERS:
            scene['clip'] = f'build/native/{sid}.mp4'
        scene['_raw'] = raw_id
        scenes.append(scene)
    if not scenes and not errors:
        errors.append('section 3: no scenes')

    narration = {}
    order = []
    current = None
    for line in sec['4']:
        s = line.strip()
        hm = SCENE_RE.match(s)
        if hm:
            current = hm.group(1).strip().lower()
            if current in narration:
                errors.append(f'section 4: scene {hm.group(1)} appears twice')
            narration[current] = []
            order.append(current)
            continue
        lm = LINE_RE.match(s)
        if lm and current is not None:
            narration[current].append(lm.group(1))
    shot_ids = [s['id'] for s in scenes]
    for sid in order:
        if not ID_RE.match(sid):
            errors.append(f'section 4: id {sid!r} does not lowercase to ^[a-z0-9-]+$')
    missing = [s['_raw'] for s in scenes if s['id'] not in narration]
    extra = [sid for sid in order if sid not in shot_ids and ID_RE.match(sid)]
    if missing or extra:
        errors.append(f'sections 3 and 4 ids do not match one to one (only in 3: {missing or "none"}; only in 4: {extra or "none"})')
    for scene in scenes:
        lines = narration.get(scene['id'])
        if lines is not None and not lines:
            errors.append(f'section 4: scene {scene["_raw"]} has no numbered sentences')
        scene['sentences'] = lines or []
    if errors:
        raise ScriptError('\n'.join(errors))

    out = Path(out_path).resolve()
    repo = out.parent.parent
    try:
        rel = os.path.relpath(Path(script_path).resolve(), repo)
    except ValueError:
        rel = str(Path(script_path).resolve())
    plan = {
        'title': title,
        'baseUrl': base_url,
        'viewport': viewport,
        'layout': layout,
        **({'targetSeconds': target} if target is not None else {}),
        'disclosures': disclosures,
        **({'storageState': storage_state} if storage_state else {}),
        'scenes': [{k: v for k, v in s.items() if k != '_raw'} for s in scenes],
        'generatedFrom': f'{rel.replace(os.sep, "/")}@sha256:{hashlib.sha256(raw).hexdigest()}',
    }
    if write:
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(plan, indent=2, ensure_ascii=False) + '\n', encoding='utf-8')
    return plan


def main(argv=None):
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(errors='backslashreplace')
        sys.stderr.reconfigure(errors='backslashreplace')
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--script', required=True, help='docs/demo/<date>-demo-script.md (schema v2)')
    parser.add_argument('--out', default='plan.json', help='plan.json to write (default: ./plan.json)')
    parser.add_argument('--estimate', action='store_true',
                        help='check the script and print the length estimate only; write nothing (before approval)')
    args = parser.parse_args(argv)
    warnings = []
    try:
        plan = project(args.script, args.out, warnings, write=not args.estimate)
    except ScriptError as error:
        print('plan_from_script: the script does not project to plan.json:', file=sys.stderr)
        for line in str(error).splitlines():
            print(f'  - {line}', file=sys.stderr)
        return 2
    if args.estimate:
        print(f'Checked {args.script}: {len(plan["scenes"])} scenes; nothing written (--estimate)')
    else:
        print(f'Wrote {args.out}: {len(plan["scenes"])} scenes from {plan["generatedFrom"]}')
    for line in warnings:
        print(f'WARNING: {line}')
    print_estimate(plan)
    return 0


if __name__ == '__main__':
    sys.exit(main())
