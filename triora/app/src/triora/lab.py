"""Laboratory value extraction. Values, units and ranges are kept exactly as
printed; flags only compare a value with the range printed by the lab."""
import re

from .lab_content import LAB_INFO


def lab_info_for(name):
    n = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', name.lower())).strip()
    best, best_len = None, 0
    for info in LAB_INFO:
        for a in info.aliases:
            hit = re.search(r'(^| )' + re.escape(a) + r'( |$)', n) if len(a) <= 3 else (a in n)
            if hit and len(a) > best_len:
                best, best_len = info, len(a)
    return best


_HEAD = re.compile(
    r'^\s*([A-Za-z][A-Za-z0-9 ()/.,%\-]{1,48}?)\s*[:\-]?\s+(\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?![\d/:])')
_FLAG = re.compile(r'^\s*(HH|LL|H|L|High|Low|\*+)(?=\s|$)', re.I)
_UNIT = re.compile(r'^\s*([A-Za-zµμ%/][A-Za-zµμ/%^0-9.]*)')
_RANGE = re.compile(r'^\s*[(\[]?\s*(\d+(?:\.\d+)?)\s*(?:-|–|to)\s*(\d+(?:\.\d+)?)\s*[)\]]?')
_LIMIT = re.compile(r'^\s*[(\[]?\s*(<=|>=|<|>|≤|≥|less than|more than|upto|up to|below|above)\s*(\d+(?:\.\d+)?)\s*[)\]]?', re.I)
_MEDICINE_LINE = re.compile(r'^\s*(?:\d+[.)]\s*)?(?:tab(?:let)?s?|cap(?:sule)?s?|syp|syrup|inj(?:ection)?|oint(?:ment)?|drops?|cream|gel|susp(?:ension)?|sachet|inhaler)\b', re.I)
_SKIP = re.compile(r'^(age|date|page|ref|sample|patient|id|no|tel|phone|mobile|collected|received|reported|bill|lab no|reg)\b', re.I)


def flag_of(value, low, high):
    try:
        v = float(value)
    except (TypeError, ValueError):
        return '?'
    if low is None and high is None:
        return '?'
    if low is not None and v < low:
        return 'L'
    if high is not None and v > high:
        return 'H'
    return 'N'


def _parse_line(line):
    m = _HEAD.match(line)
    if not m:
        return None
    name, value = m.group(1).strip(), m.group(2).replace(',', '')
    rest = line[m.end():]
    printed = None
    f = _FLAG.match(rest)
    if f:
        printed = 'H' if f.group(1).upper().startswith('H') else 'L' if f.group(1).upper().startswith('L') else None
        rest = rest[f.end():]
    unit = ''
    u = _UNIT.match(rest)
    if u and not _LIMIT.match(rest):
        unit, rest = u.group(1), rest[u.end():]
    low = high = None
    rng = ''
    r = _RANGE.match(rest)
    if r:
        low, high = float(r.group(1)), float(r.group(2))
        rng = f'{r.group(1)} - {r.group(2)}'
        rest = rest[r.end():]
    else:
        lim = _LIMIT.match(rest)
        if lim:
            op, num = lim.group(1).lower(), float(lim.group(2))
            if op in ('<', '<=', '≤', 'less than', 'upto', 'up to', 'below'):
                high = num
                rng = f'< {lim.group(2)}'
            else:
                low = num
                rng = f'> {lim.group(2)}'
            rest = rest[lim.end():]
    if not unit:
        u = _UNIT.match(rest)
        if u:
            unit = u.group(1)
    return name, value, unit, rng, low, high, printed


def parse_lab_values(text):
    out = []
    for raw in re.split(r'[\r\n]+', text or ''):
        line = raw.strip()
        if len(line) < 4 or len(line) > 160 or _MEDICINE_LINE.match(line):
            continue
        parsed = _parse_line(line)
        if not parsed:
            continue
        name, value, unit, rng, low, high, printed = parsed
        if _SKIP.match(name):
            continue
        if lab_info_for(name) is None and not rng:
            continue
        out.append({'name': name, 'value': value, 'unit': unit, 'range': rng,
                    'low': low, 'high': high, 'printedFlag': printed, 'line': line})
        if len(out) >= 60:
            break
    return out


def explain(values):
    """Adds the flag and a plain-language explanation (en/hi/mr) to each value."""
    for v in values:
        v['flag'] = flag_of(v.get('value'), v.get('low'), v.get('high'))
        if v['flag'] == '?' and v.get('printedFlag') in ('H', 'L'):
            v['flag'] = v['printedFlag']          # no range printed: use the lab's own H / L mark
        info = lab_info_for(v.get('name', ''))
        if info is None:
            v['meaning'] = None
            continue
        parts = [info.about]
        if v['flag'] == 'H':
            parts.append(info.high)
        elif v['flag'] == 'L':
            parts.append(info.low)
        v['meaning'] = [' '.join(getattr(p, lang) for p in parts) for lang in ('en', 'hi', 'mr')]
    return values
