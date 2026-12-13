"""Offline text extraction (PDF, Word .docx, text) and clinical text analysis."""
import html
import re
import unicodedata
import zipfile

from . import simplify
from .lab import explain, parse_lab_values
from .symptoms import SYMPTOMS


# ------------------------------------------------------------------ text clean-up
_KEEP_CTRL = {'\n', '\t'}
_WORDS = set("""
the and of to in for with on by is are was were be not no yes from at as or this that
test tests result results value values range ranges reference ref normal abnormal high low unit units
patient name age sex male female date report reports sample collected received reported lab laboratory
doctor dr hospital clinic pathology blood serum plasma urine count total method remarks interpretation
hemoglobin haemoglobin glucose sugar fasting cholesterol creatinine urea platelet platelets wbc rbc
thyroid tsh vitamin iron bilirubin protein albumin sodium potassium chloride calcium uric acid
fever cough pain headache vomiting history diagnosis treatment advice medicine tablet dose daily
mg dl ml gm cumm lakh cells per page end signature pathologist consultant
""".split())


def clean_text(text):
    """Repairs and removes characters that cannot be displayed.

    Many lab-software PDFs use 'symbol' fonts whose characters come out in the Unicode
    private-use range U+F020-U+F0FF; subtracting 0xF000 gives back the real letter."""
    if not text:
        return ''
    out = []
    for ch in text:
        o = ord(ch)
        if 0xF020 <= o <= 0xF0FF:
            ch = chr(o - 0xF000)
        out.append(ch)
    text = unicodedata.normalize('NFKC', ''.join(out))
    keep = []
    for ch in text:
        if ch in _KEEP_CTRL:
            keep.append(ch)
            continue
        cat = unicodedata.category(ch)
        if cat in ('Cc', 'Cf', 'Co', 'Cn', 'Cs') or ch == '\ufffd':
            keep.append(' ')
        else:
            keep.append(ch)
    text = ''.join(keep)
    text = re.sub(r'[ \t\u00a0]+', ' ', text)
    text = re.sub(r' *\n *', '\n', text)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def text_quality(text):
    """Returns (score 0-1, number of words, share of known words) for extracted text."""
    chars = [c for c in text if not c.isspace()]
    if not chars:
        return 0.0, 0, 0.0
    readable = 0
    for c in chars:
        if c.isdigit() or c in '.,:;/%()[]-+<>=*#&\'"' or ('a' <= c.lower() <= 'z'):
            readable += 1
        elif '\u0900' <= c <= '\u097f':      # Devanagari (Hindi / Marathi)
            readable += 1
        elif c in '°µ±–—’“”•×':
            readable += 1
    words = re.findall(r'[A-Za-z]{2,}', text)
    known = sum(1 for w in words if w.lower() in _WORDS)
    known_share = known / len(words) if words else 0.0
    return readable / len(chars), len(words), known_share


def needs_ocr(text):
    score, words, known_share = text_quality(text)
    if words < 8 or score < 0.85:
        return True
    if words >= 30 and known_share < 0.04:     # letters, but not real words (wrong font mapping)
        return True
    return False


# ------------------------------------------------------------------ extraction
def _pdf_text(path):
    from pypdf import PdfReader
    reader = PdfReader(path)
    if reader.is_encrypted:
        reader.decrypt('')               # most report PDFs only restrict printing / copying
    pages = list(reader.pages)[:40]
    best, best_score = '', -1.0
    for mode in ('plain', 'layout'):
        try:
            parts = [(pg.extract_text(extraction_mode=mode) if mode == 'layout' else pg.extract_text()) or '' for pg in pages]
        except Exception:
            continue
        txt = clean_text('\n'.join(parts))
        score, words, known = text_quality(txt)
        rank = score + min(words, 200) / 400 + known
        if rank > best_score:
            best, best_score = txt, rank
    return best, len(pages)


def extract_text(path):
    lower = path.lower()
    if lower.endswith('.pdf'):
        return _pdf_text(path)[0]
    if lower.endswith('.docx'):
        with zipfile.ZipFile(path) as z:
            xml = z.read('word/document.xml').decode('utf-8', 'replace')
        xml = re.sub(r'</w:p>', '\n', xml)
        xml = re.sub(r'<w:tab[^>]*/>', '\t', xml)
        xml = re.sub(r'<w:br[^>]*/>', '\n', xml)
        xml = re.sub(r'</w:tc>', '  ', xml)
        text = html.unescape(re.sub(r'<[^>]+>', '', xml))
        return clean_text(text)
    if lower.endswith('.txt') or lower.endswith('.csv'):
        with open(path, 'rb') as f:
            raw = f.read()
        for enc in ('utf-8-sig', 'utf-16', 'cp1252'):
            try:
                return clean_text(raw.decode(enc))
            except UnicodeDecodeError:
                continue
        return clean_text(raw.decode('latin-1'))
    return ''


def extract(path):
    """API: text of a document, plus whether the phone should read the page images (OCR)."""
    lower = path.lower()
    is_pdf = lower.endswith('.pdf')
    try:
        if is_pdf:
            text, pages = _pdf_text(path)
        else:
            text, pages = extract_text(path), 1
    except Exception as e:  # damaged or protected file: let the phone try OCR on the page images
        locked = 'decrypt' in str(e).lower() or 'password' in str(e).lower()
        return {'text': '', 'needsOcr': is_pdf and not locked, 'locked': locked, 'pages': 0, 'error': str(e)}
    ocr = is_pdf and needs_ocr(text)
    return {'text': '' if ocr else text, 'needsOcr': ocr, 'pages': pages}


def ocr_text(lines):
    """Rebuilds reading order from OCR lines (with their boxes) so that table rows such as
    'Hemoglobin  10.4  g/dL  12-15' stay on one line even when the columns were read separately."""
    pages = {}
    for ln in lines or []:
        t = clean_text(str(ln.get('text', '')))
        if not t:
            continue
        try:
            top, bottom = float(ln['top']), float(ln['bottom'])
            left, right = float(ln['left']), float(ln['right'])
        except (KeyError, TypeError, ValueError):
            continue
        pages.setdefault(int(ln.get('page', 1)), []).append((top, bottom, left, right, t))
    out = []
    for page in sorted(pages):
        items = sorted(pages[page], key=lambda i: ((i[0] + i[1]) / 2, i[2]))
        heights = sorted(i[1] - i[0] for i in items)
        h = max(heights[len(heights) // 2], 1.0)
        rows = []
        for it in items:
            cy = (it[0] + it[1]) / 2
            if rows and abs(cy - rows[-1]['cy']) <= h * 0.55:
                row = rows[-1]
                row['items'].append(it)
                row['cy'] = sum((i[0] + i[1]) / 2 for i in row['items']) / len(row['items'])
            else:
                rows.append({'cy': cy, 'items': [it]})
        for row in rows:
            row['items'].sort(key=lambda i: i[2])
            out.append('  '.join(i[4] for i in row['items']))
        out.append('')
    return clean_text('\n'.join(out))


_NEGATION = re.compile(r'\b(no|not|denies|denied|without|negative for|absence of|absent|nil|free of|ruled out|r/o)\b[^.;\n]{0,40}$', re.I)

_VITALS = [
    ('Temperature', r'\b(?:temp(?:erature)?)\s*[:\-]?\s*(\d{2,3}(?:\.\d)?\s*°?\s*[CF]?)'),
    ('Pulse / heart rate', r'\b(?:pulse|heart rate|hr|pr)\b\s*[:\-]?\s*(\d{2,3})\s*(?:/min|bpm|beats)?'),
    ('Respiratory rate', r'\b(?:resp(?:iratory)? rate|rr)\b\s*[:\-]?\s*(\d{1,2})'),
    ('SpO2', r'\b(?:spo2|sp02|oxygen saturation|o2 sat)\s*[:\-]?\s*(\d{2,3}\s*%?)'),
    ('Blood pressure', r'\b(?:bp|blood pressure)\b\s*[:\-]?\s*(\d{2,3}\s*/\s*\d{2,3})'),
    ('Weight', r'\b(?:weight|wt)\b\s*[:\-]?\s*(\d{1,3}(?:\.\d+)?\s*kg)'),
]


def analyse(text):
    text = clean_text(text or '')
    lower = text.lower()
    pos, neg = {}, {}
    for clause in re.split(r'[.;\n]+', lower):
        for s in SYMPTOMS:
            for kw in s.keywords:
                idx = clause.find(kw)
                if idx < 0:
                    continue
                evidence = clause.strip()
                short = evidence if len(evidence) <= 120 else evidence[:117] + '...'
                if _NEGATION.search(clause[:idx]):
                    if s.id not in pos:
                        neg[s.id] = short
                else:
                    pos[s.id] = short
                    neg.pop(s.id, None)
                break
    vitals = {}
    for key, pattern in _VITALS:
        m = re.search(pattern, text or '', re.I)
        if m:
            vitals[key] = m.group(1).strip()
    result = {
        'positives': [{'id': k, 'evidence': v} for k, v in pos.items()],
        'negatives': [{'id': k, 'evidence': v} for k, v in neg.items()],
        'vitals': vitals,
        'labs': explain(parse_lab_values(text)),
    }
    result['summary'] = simplify.summarise(text, result)   # the report explained in simple words
    return result
