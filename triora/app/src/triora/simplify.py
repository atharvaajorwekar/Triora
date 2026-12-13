# -*- coding: utf-8 -*-
"""Explains an uploaded medical report in short, simple words (English, Hindi, Marathi).

Input: the report text and the analysis from documents.analyse().
Output: a 'summary' that the Flutter review screen shows section by section:
what the report is, the details printed on it, each test result in plain words,
body readings, medicines written on it, the doctor's / lab's notes with medical
words explained, and what to do next. Everything is done offline with simple rules.
"""
import re

from .lab import lab_info_for
from .model import t


def tx(s):
    return t(s).json()


def _fmt(n):
    return ('%g' % n) if n is not None else ''


# ------------------------------------------------------------------ what kind of report
KINDS = [
    ('Complete blood count (CBC)|संपूर्ण रक्त गणना (CBC)|संपूर्ण रक्त गणना (CBC)',
     ['haemoglobin', 'hemoglobin', 'wbc', 'platelet', 'rbc', 'pcv', 'mcv', 'neutrophil', 'lymphocyte', 'cbc',
      'complete blood count', 'hemogram', 'haemogram']),
    ('Blood sugar|रक्त शर्करा (शुगर)|रक्तशर्करा (साखर)', ['glucose', 'blood sugar', 'hba1c', 'fbs', 'ppbs', 'rbs']),
    ('Cholesterol and blood fats (lipid profile)|कोलेस्ट्रॉल और रक्त वसा (लिपिड प्रोफ़ाइल)|कोलेस्टेरॉल व रक्तातील चरबी (लिपिड प्रोफाइल)',
     ['cholesterol', 'triglyceride', 'triglycerides', 'hdl', 'ldl', 'lipid']),
    ('Liver tests|लिवर की जाँच|यकृत तपासणी', ['sgpt', 'sgot', 'bilirubin', 'alkaline phosphatase', 'albumin', 'liver function', 'lft', 'ggt']),
    ('Kidney tests|गुर्दे (किडनी) की जाँच|मूत्रपिंड (किडनी) तपासणी',
     ['creatinine', 'urea', 'uric acid', 'kidney function', 'kft', 'rft', 'sodium', 'potassium']),
    ('Thyroid|थायरॉइड|थायरॉईड', ['tsh', 't3', 't4', 'thyroid']),
    ('Vitamins|विटामिन|जीवनसत्त्वे', ['vitamin d', 'vitamin b12', 'b12']),
    ('Urine test|पेशाब की जाँच|लघवी तपासणी', ['urine', 'pus cells', 'epithelial cells', 'urinalysis']),
    ('Scan or X-ray report|स्कैन या एक्स-रे रिपोर्ट|स्कॅन किंवा एक्स-रे अहवाल',
     ['x-ray', 'xray', 'ultrasound', 'usg', 'sonography', 'ct scan', 'mri', 'radiograph', 'ecg', '2d echo']),
    ('Hospital discharge summary|अस्पताल से छुट्टी का सारांश|रुग्णालय डिस्चार्ज सारांश',
     ['discharge summary', 'date of admission', 'date of discharge']),
]
PRESCRIPTION = 'Prescription (medicines)|पर्चा (दवाइयाँ)|प्रिस्क्रिप्शन (औषधे)'


def _kinds(lower, has_meds):
    found = []
    for label, words in KINDS:
        if any(re.search(r'(?<![a-z0-9])' + re.escape(w) + r'(?![a-z0-9])', lower) for w in words):
            found.append(t(label))
    if has_meds:
        found.append(t(PRESCRIPTION))
    return found


# ------------------------------------------------------------------ details printed on the report
_DETAILS = [
    ('Name|नाम|नाव', r"(?:patient'?s?\s*name|name\s*of\s*patient|^name)\s*[:\-]\s*(?:mr\.?|mrs\.?|ms\.?|miss|master|baby)?\s*"
                     r"([A-Za-z][A-Za-z .]{1,40}?)(?=\s{2,}|\s+(?:age|sex|gender|date|ref|id|uhid|mobile|lab)\b|$)"),
    ('Age|उम्र|वय', r'\bage\b(?:\s*/\s*(?:sex|gender))?\s*[:\-]\s*(\d{1,3}\s*(?:y(?:ears?|rs?)?|m(?:onths?)?)?)'),
    ('Sex|लिंग|लिंग', r'(?:\bsex\b|\bgender\b|\bage\s*/\s*sex\s*[:\-]\s*\d{1,3}\s*\w*\s*/)\s*[:\-]?\s*(male|female|m|f)\b'),
    ('Date|तारीख|तारीख', r'(?:report(?:ed)?\s*(?:date|on)?|collected\s*(?:on|date)?|sample\s*date|date)\s*[:\-]?\s*'
                         r'(\d{1,2}[/\-.]\d{1,2}[/\-.]\d{2,4}|\d{1,2}[\s\-][A-Za-z]{3,9}[\s\-,]+\d{2,4})'),
    ('Doctor|डॉक्टर|डॉक्टर', r'(?:ref(?:erred)?\.?\s*(?:by|dr\.?)|referring\s*doctor|consultant)\s*[:\-]?\s*'
                            r'((?:dr\.?\s*)?[A-Za-z][A-Za-z .]{1,40}?)(?=\s{2,}|$)'),
]


def _details(lines):
    out = []
    for label, pattern in _DETAILS:
        rx = re.compile(pattern, re.I)
        for line in lines[:60]:
            m = rx.search(line.strip())
            if m:
                value = m.group(1).strip(' .:-')
                if label.startswith('Sex'):
                    value = {'m': 'Male', 'f': 'Female'}.get(value.lower(), value.title())
                if value and len(value) > 0:
                    out.append([tx(label), value])
                break
    return out


# ------------------------------------------------------------------ usual ranges (only when the report prints none)
# name aliases, low, high, accepted units, sensible value window (to avoid wrong units)
USUAL = [
    (['haemoglobin', 'hemoglobin', 'hb', 'hgb'], 12, 17, ['g/dl', 'gm/dl', 'g%', 'gm%', 'gms%'], (2, 25)),
    (['wbc', 'total leucocyte count', 'total leukocyte count', 'tlc', 'white blood cell', 'total wbc'], 4000, 11000, [], (500, 100000)),
    (['wbc', 'total leucocyte count', 'total leukocyte count', 'tlc', 'white blood cell', 'total wbc'], 4, 11, [], (0.3, 100)),
    (['platelet', 'platelets', 'platelet count', 'plt'], 150000, 450000, [], (5000, 2000000)),
    (['platelet', 'platelets', 'platelet count', 'plt'], 150, 450, [], (5, 2000)),
    (['platelet', 'platelets', 'platelet count', 'plt'], 1.5, 4.5, ['lakh', 'lakhs', 'lakh/cumm', 'lakhs/cumm'], (0.05, 20)),
    (['rbc', 'red blood cell', 'rbc count', 'total rbc'], 4.2, 5.9, [], (1, 9)),
    (['pcv', 'hct', 'haematocrit', 'hematocrit', 'packed cell volume'], 36, 50, ['%', ''], (10, 75)),
    (['mcv'], 80, 100, ['fl', ''], (40, 150)),
    (['mch'], 27, 32, ['pg', ''], (10, 50)),
    (['mchc'], 32, 36, ['g/dl', 'gm/dl', '%', ''], (20, 45)),
    (['rdw'], 11.5, 14.5, ['%', ''], (5, 40)),
    (['neutrophils', 'neutrophil', 'polymorphs'], 40, 75, ['%', ''], (0, 100)),
    (['lymphocytes', 'lymphocyte'], 20, 45, ['%', ''], (0, 100)),
    (['eosinophils', 'eosinophil'], 1, 6, ['%', ''], (0, 100)),
    (['monocytes', 'monocyte'], 2, 10, ['%', ''], (0, 100)),
    (['basophils', 'basophil'], 0, 1, ['%', ''], (0, 100)),
    (['fasting blood sugar', 'fasting glucose', 'fbs', 'glucose fasting', 'fasting plasma glucose', 'blood sugar fasting'], 70, 100, ['mg/dl', ''], (20, 800)),
    (['fasting blood sugar', 'fasting glucose', 'fbs', 'glucose fasting', 'fasting plasma glucose', 'blood sugar fasting'], 3.9, 5.6, ['mmol/l'], (1, 45)),
    (['random blood sugar', 'rbs', 'post prandial', 'postprandial', 'ppbs', 'pp blood sugar', 'glucose random', 'glucose pp'], None, 140, ['mg/dl', ''], (20, 800)),
    (['total cholesterol', 'cholesterol', 'serum cholesterol'], None, 200, ['mg/dl', ''], (50, 600)),
    (['ldl', 'ldl cholesterol'], None, 100, ['mg/dl', ''], (10, 400)),
    (['hdl', 'hdl cholesterol'], 40, None, ['mg/dl', ''], (5, 150)),
    (['triglycerides', 'triglyceride', 'tg'], None, 150, ['mg/dl', ''], (20, 3000)),
    (['vldl', 'vldl cholesterol'], 5, 40, ['mg/dl', ''], (1, 300)),
    (['creatinine', 'serum creatinine', 's. creatinine'], 0.6, 1.3, ['mg/dl', ''], (0.1, 20)),
    (['urea', 'blood urea'], 15, 45, ['mg/dl', ''], (2, 400)),
    (['bun'], 7, 20, ['mg/dl', ''], (1, 200)),
    (['uric acid', 'serum uric acid'], 3.5, 7.2, ['mg/dl', ''], (0.5, 20)),
    (['sgpt', 'alt', 'alanine aminotransferase'], 0, 40, ['u/l', 'iu/l', ''], (1, 5000)),
    (['sgot', 'ast', 'aspartate aminotransferase'], 0, 40, ['u/l', 'iu/l', ''], (1, 5000)),
    (['bilirubin', 'total bilirubin', 'serum bilirubin'], 0.2, 1.2, ['mg/dl', ''], (0.05, 40)),
    (['alkaline phosphatase', 'alp'], 44, 147, ['u/l', 'iu/l', ''], (5, 3000)),
    (['albumin', 'serum albumin'], 3.5, 5.0, ['g/dl', 'gm/dl', ''], (1, 7)),
    (['total protein', 'serum protein'], 6.0, 8.3, ['g/dl', 'gm/dl', ''], (2, 12)),
    (['ggt', 'gamma gt'], 0, 55, ['u/l', 'iu/l', ''], (1, 3000)),
    (['tsh', 'thyroid stimulating hormone'], 0.4, 4.5, ['uiu/ml', 'µiu/ml', 'μiu/ml', 'miu/l', ''], (0.001, 200)),
    (['vitamin d', 'vit d', '25 oh vitamin d'], 30, 100, ['ng/ml', ''], (1, 200)),
    (['vitamin b12', 'b12'], 200, 900, ['pg/ml', ''], (30, 3000)),
    (['esr'], 0, 20, ['mm/hr', 'mm/1hr', 'mm/1st hr', ''], (0, 150)),
    (['sodium', 'serum sodium'], 135, 145, ['mmol/l', 'meq/l', ''], (100, 180)),
    (['potassium', 'serum potassium'], 3.5, 5.1, ['mmol/l', 'meq/l', ''], (1, 10)),
    (['chloride', 'serum chloride'], 98, 107, ['mmol/l', 'meq/l', ''], (60, 140)),
    (['calcium', 'serum calcium'], 8.5, 10.5, ['mg/dl', ''], (3, 18)),
]
_NO_USUAL = ('absolute', 'binding', 'tibc', 'ratio', 'urine', 'free t', 'ft3', 'ft4', 'estimated', 'average')


def _alias_hit(alias, n):
    return re.search(r'(^| )' + re.escape(alias) + r'( |$)', n) if len(alias) <= 3 else alias in n


def _usual_range(name, value, unit):
    n = re.sub(r'\s+', ' ', re.sub(r'[^a-z0-9 ]', ' ', name.lower())).strip()
    if any(x in name.lower() for x in _NO_USUAL):
        return None
    u = unit.lower().replace(' ', '')
    for aliases, lo, hi, units, (vmin, vmax) in USUAL:
        if not any(_alias_hit(a, n) for a in aliases):
            continue
        if units and u and u not in units:
            continue
        if vmin <= value <= vmax:
            return lo, hi
    return None


# ------------------------------------------------------------------ test results in plain words
def _sugar_text(name, v):
    n = name.lower()
    if 'a1c' in n or 'glycated' in n or 'glycosylated' in n:
        if v < 5.7:
            return 'N', tx('Normal. Your average sugar over the last 3 months is in the healthy range.|सामान्य। पिछले 3 महीनों की औसत शुगर ठीक है।|सामान्य. मागील 3 महिन्यांची सरासरी साखर योग्य आहे.')
        if v < 6.5:
            return 'H', tx('In the pre-diabetes range (5.7 to 6.4). Sugar is a little high. Diet, exercise and a doctor visit can help.|प्री-डायबिटीज़ सीमा में (5.7 से 6.4)। शुगर थोड़ी ज़्यादा है। आहार, व्यायाम और डॉक्टर से सलाह मदद करेगी।|पूर्व-मधुमेह पातळीत (5.7 ते 6.4). साखर थोडी जास्त आहे. आहार, व्यायाम व डॉक्टरांचा सल्ला उपयोगी.')
        return 'H', tx('In the diabetes range (6.5 or more). Please see a doctor.|डायबिटीज़ सीमा में (6.5 या अधिक)। कृपया डॉक्टर से मिलें।|मधुमेह पातळीत (6.5 किंवा जास्त). कृपया डॉक्टरांना भेटा.')
    return None


def _status(flag, value, low, high):
    if flag == 'N':
        return tx('Normal|सामान्य|सामान्य')
    if flag == 'H':
        far = high is not None and high > 0 and value > high * 1.25
        return tx('High|ज़्यादा|जास्त') if far else tx('A little high|थोड़ा ज़्यादा|थोडे जास्त')
    if flag == 'L':
        far = low is not None and low > 0 and value < low * 0.8
        return tx('Low|कम|कमी') if far else tx('A little low|थोड़ा कम|थोडे कमी')
    return tx('No normal range given|सामान्य सीमा नहीं दी गई|सामान्य मर्यादा दिलेली नाही')


def _flag(value, low, high):
    if low is not None and value < low:
        return 'L'
    if high is not None and value > high:
        return 'H'
    return 'N'


def _range_text(low, high):
    if low is not None and high is not None:
        return f'{_fmt(low)} - {_fmt(high)}'
    if high is not None:
        return f'< {_fmt(high)}'
    if low is not None:
        return f'> {_fmt(low)}'
    return ''


# serious values that should be seen by a doctor soon
def _very_abnormal(name, v):
    n = name.lower()
    rules = [
        (('haemoglobin', 'hemoglobin'), lambda x: x < 7),
        (('platelet',), lambda x: x < 50000 if x >= 1000 else (x < 50 if x >= 10 else x < 0.5)),
        (('glucose', 'sugar', 'fbs', 'rbs', 'ppbs'), lambda x: x > 300 or x < 54),
        (('potassium',), lambda x: x > 6 or x < 3),
        (('sodium',), lambda x: x > 155 or x < 125),
        (('creatinine',), lambda x: x > 4),
    ]
    for keys, rule in rules:
        if any(k in n for k in keys):
            try:
                return bool(rule(v))
            except Exception:
                return False
    return False


def _tests(labs):
    out = []
    for lv in labs:
        try:
            value = float(lv['value'])
        except (TypeError, ValueError):
            continue
        name, unit = lv['name'], lv.get('unit', '')
        low, high, flag = lv.get('low'), lv.get('high'), lv.get('flag', '?')
        source = 'report' if lv.get('range') else ''
        info = lab_info_for(name)
        status, note = None, None
        sugar = _sugar_text(name, value)
        if sugar and not lv.get('range'):
            flag, note = sugar
            status = tx('Normal|सामान्य|सामान्य') if flag == 'N' else tx('High|ज़्यादा|जास्त')
            low, high, source = None, 5.7, 'usual'
        else:
            if flag == '?':
                usual = _usual_range(name, value, unit)
                if usual:
                    low, high = usual
                    flag, source = _flag(value, low, high), 'usual'
            status = _status(flag, value, low, high)
        meaning = None
        if info is not None:
            meaning = info.high.json() if flag == 'H' else info.low.json() if flag == 'L' else None
        if note:
            meaning = note
        rng = lv.get('range') or _range_text(low, high)
        out.append({
            'name': name, 'value': lv['value'], 'unit': unit, 'range': rng, 'rangeSource': source if rng else '',
            'flag': flag, 'status': status, 'about': info.about.json() if info else None, 'meaning': meaning,
            'serious': flag in ('H', 'L') and _very_abnormal(name, value),
        })
    return out


# ------------------------------------------------------------------ body readings (vitals)
def _num(s):
    m = re.search(r'\d+(?:\.\d+)?', s or '')
    return float(m.group(0)) if m else None


def _readings(vitals):
    out = []
    for key, raw in vitals.items():
        v = _num(raw)
        name, status, level = None, None, 'ok'
        if key == 'Temperature' and v is not None:
            f = v if (v > 45 or 'f' in raw.lower()) else v * 9 / 5 + 32
            name = tx('Body temperature|शरीर का तापमान|शरीराचे तापमान')
            if f >= 103:
                status, level = tx('High fever.|तेज़ बुखार।|जास्त ताप.'), 'alert'
            elif f >= 100.4:
                status, level = tx('Fever.|बुखार।|ताप.'), 'warn'
            elif f < 95:
                status, level = tx('Body temperature is too low.|शरीर का तापमान बहुत कम है।|शरीराचे तापमान खूप कमी आहे.'), 'alert'
            else:
                status = tx('Normal, no fever.|सामान्य, बुखार नहीं।|सामान्य, ताप नाही.')
        elif key == 'Pulse / heart rate' and v is not None:
            name = tx('Pulse (heartbeats per minute)|नब्ज़ (हर मिनट धड़कन)|नाडी (प्रति मिनिट ठोके)')
            if v > 100:
                status, level = tx('Faster than normal (normal is 60 to 100).|सामान्य से तेज़ (सामान्य 60 से 100)।|सामान्यपेक्षा जलद (सामान्य 60 ते 100).'), 'warn'
            elif v < 60:
                status, level = tx('Slower than normal (normal is 60 to 100).|सामान्य से धीमी (सामान्य 60 से 100)।|सामान्यपेक्षा मंद (सामान्य 60 ते 100).'), 'warn'
            else:
                status = tx('Normal (60 to 100).|सामान्य (60 से 100)।|सामान्य (60 ते 100).')
        elif key == 'Respiratory rate' and v is not None:
            name = tx('Breathing rate (breaths per minute)|साँस की दर (हर मिनट)|श्वसन दर (प्रति मिनिट)')
            if v > 20 or v < 12:
                status, level = tx('Not in the normal range (12 to 20).|सामान्य सीमा में नहीं (12 से 20)।|सामान्य मर्यादेत नाही (12 ते 20).'), 'warn'
            else:
                status = tx('Normal (12 to 20).|सामान्य (12 से 20)।|सामान्य (12 ते 20).')
        elif key == 'SpO2' and v is not None:
            name = tx('Oxygen in blood (SpO2)|खून में ऑक्सीजन (SpO2)|रक्तातील ऑक्सिजन (SpO2)')
            if v < 92:
                status, level = tx('Low oxygen. See a doctor today.|ऑक्सीजन कम है। आज ही डॉक्टर को दिखाएँ।|ऑक्सिजन कमी आहे. आजच डॉक्टरांना दाखवा.'), 'alert'
            elif v < 95:
                status, level = tx('A little low (normal is 95 or more).|थोड़ा कम (सामान्य 95 या अधिक)।|थोडे कमी (सामान्य 95 किंवा जास्त).'), 'warn'
            else:
                status = tx('Normal (95 or more).|सामान्य (95 या अधिक)।|सामान्य (95 किंवा जास्त).')
        elif key == 'Blood pressure':
            m = re.search(r'(\d{2,3})\s*/\s*(\d{2,3})', raw)
            if not m:
                continue
            s_, d_ = int(m.group(1)), int(m.group(2))
            name = tx('Blood pressure|ब्लड प्रेशर (रक्तचाप)|रक्तदाब')
            if s_ >= 180 or d_ >= 120:
                status, level = tx('Very high. See a doctor today.|बहुत ज़्यादा। आज ही डॉक्टर को दिखाएँ।|खूप जास्त. आजच डॉक्टरांना दाखवा.'), 'alert'
            elif s_ >= 140 or d_ >= 90:
                status, level = tx('High blood pressure.|हाई ब्लड प्रेशर।|उच्च रक्तदाब.'), 'warn'
            elif s_ >= 120 or d_ >= 80:
                status, level = tx('A little high (best is below 120/80).|थोड़ा ज़्यादा (सबसे अच्छा 120/80 से कम)।|थोडे जास्त (सर्वोत्तम 120/80 पेक्षा कमी).'), 'warn'
            elif s_ < 90 or d_ < 60:
                status, level = tx('Low blood pressure.|लो ब्लड प्रेशर।|कमी रक्तदाब.'), 'warn'
            else:
                status = tx('Normal.|सामान्य।|सामान्य.')
        elif key == 'Weight':
            name = tx('Weight|वज़न|वजन')
            status = tx('Recorded on the report.|रिपोर्ट में लिखा है।|अहवालात नोंदवले आहे.')
        if name:
            out.append({'name': name, 'value': raw, 'status': status, 'level': level})
    return out


# ------------------------------------------------------------------ medicines written on the report
_MED = re.compile(r'^\s*(?:\d+[.)]\s*)?(tab(?:let)?s?|cap(?:sule)?s?|syp|syrup|inj(?:ection)?|oint(?:ment)?|drops?|cream|gel|'
                  r'susp(?:ension)?|sachet|inhaler)\b\.?\s+(.+)$', re.I)
_FORMS = {'tab': 'Tablet|गोली|गोळी', 'cap': 'Capsule|कैप्सूल|कॅप्सूल', 'syp': 'Syrup|सिरप|सिरप', 'syr': 'Syrup|सिरप|सिरप',
          'inj': 'Injection|इंजेक्शन|इंजेक्शन', 'oin': 'Ointment|मरहम|मलम', 'dro': 'Drops|ड्रॉप्स|थेंब',
          'cre': 'Cream|क्रीम|क्रीम', 'gel': 'Gel|जेल|जेल', 'sus': 'Syrup|सिरप|सिरप', 'sac': 'Sachet|पाउच|पाऊच',
          'inh': 'Inhaler|इनहेलर|इनहेलर'}
# (abbreviations written in capitals, plain-English phrase, meaning)
_TIMES = [(['OD'], r'\bonce\s+(?:a\s+)?(?:daily|day)\b', 'once a day|दिन में एक बार|दिवसातून एकदा'),
          (['BD', 'BID'], r'\btwice\s+(?:a\s+)?(?:daily|day)\b', 'twice a day|दिन में दो बार|दिवसातून दोनदा'),
          (['TDS', 'TID'], r'\b(?:thrice\s+(?:a\s+)?(?:daily|day)|three\s+times)\b', 'three times a day|दिन में तीन बार|दिवसातून तीनदा'),
          (['QID'], r'\bfour\s+times\b', 'four times a day|दिन में चार बार|दिवसातून चारदा'),
          (['HS'], r'\bat\s+bed\s*time\b', 'at bedtime|सोते समय|झोपताना'),
          (['SOS', 'PRN'], r'\b(?:if|when)\s+needed\b', 'only when needed|ज़रूरत होने पर ही|गरज असेल तेव्हाच'),
          (['STAT'], None, 'right away, one time|तुरंत, एक बार|लगेच, एकदा'),
          (['AC'], r'\b(?:before\s+(?:food|meals?)|empty\s+stomach)\b', 'before food|खाने से पहले|जेवणापूर्वी'),
          (['PC'], r'\bafter\s+(?:food|meals?)\b', 'after food|खाने के बाद|जेवणानंतर')]


def _medicines(lines):
    out = []
    for line in lines:
        m = _MED.match(line)
        if not m:
            continue
        form = t(_FORMS.get(m.group(1).lower()[:3], 'Medicine|दवा|औषध'))
        rest = m.group(2).strip()
        name = re.split(r'\s(?=[0-9½]\s*-\s*[0-9½]\s*-|\b(?:OD|BD|BID|TDS|TID|QID|HS|SOS|PRN|STAT|AC|PC)\b|x\s*\d|×|for\s+\d)', rest)[0].strip(' -,')
        parts = {'en': [], 'hi': [], 'mr': []}

        def add(s):
            p = t(s)
            parts['en'].append(p.en); parts['hi'].append(p.hi); parts['mr'].append(p.mr)

        f = re.search(r'(?<![\d.])([0-9½])\s*-\s*([0-9½])\s*-\s*([0-9½])(?:\s*-\s*([0-9½]))?(?![\d.])', rest)
        if f:
            counts = [g for g in f.groups() if g is not None]
            slots = (['in the morning|सुबह|सकाळी', 'in the afternoon|दोपहर|दुपारी', 'at night|रात को|रात्री'] if len(counts) == 3 else
                     ['in the morning|सुबह|सकाळी', 'in the afternoon|दोपहर|दुपारी', 'in the evening|शाम|संध्याकाळी', 'at night|रात को|रात्री'])
            for c, s in zip(counts, slots):
                if c not in ('0',):
                    sl = t(s)
                    parts['en'].append(f'{c} {sl.en}'); parts['hi'].append(f'{sl.hi} {c}'); parts['mr'].append(f'{sl.mr} {c}')
        for abbrs, phrase, label in _TIMES:
            if any(re.search(r'\b' + a + r'\b', rest) for a in abbrs) or (phrase and re.search(phrase, rest, re.I)):
                add(label)
        dur = re.search(r'(?:x|×|for)\s*(\d+)\s*(days?|d\b|weeks?|wks?|months?)', rest, re.I)
        if dur:
            n, u = dur.group(1), dur.group(2).lower()
            unit = 'days|दिन|दिवस' if u.startswith('d') else 'weeks|हफ़्ते|आठवडे' if u.startswith('w') else 'months|महीने|महिने'
            ut = t(unit)
            parts['en'].append(f'for {n} {ut.en}'); parts['hi'].append(f'{n} {ut.hi} तक'); parts['mr'].append(f'{n} {ut.mr}')
        how = [', '.join(parts[l]) for l in ('en', 'hi', 'mr')] if parts['en'] else tx(
            'Take exactly as your doctor told you.|डॉक्टर के बताए अनुसार ही लें।|डॉक्टरांनी सांगितल्याप्रमाणेच घ्या.')
        out.append({'line': line.strip(), 'name': name or rest, 'form': form.json(), 'how': how})
        if len(out) >= 15:
            break
    return out


# ------------------------------------------------------------------ medical words in simple language
WORDS = [
    (['hypertension'], 'high blood pressure|हाई ब्लड प्रेशर|उच्च रक्तदाब'),
    (['hypotension'], 'low blood pressure|लो ब्लड प्रेशर|कमी रक्तदाब'),
    (['diabetes mellitus', 'diabetes', 't2dm', 'dm'], 'diabetes - high blood sugar|डायबिटीज़ - खून में ज़्यादा शुगर|मधुमेह - रक्तात जास्त साखर'),
    (['microcytic'], 'small red blood cells, often from low iron|छोटी लाल रक्त कोशिकाएँ, अक्सर आयरन की कमी से|लहान लाल रक्तपेशी, बहुधा लोहाच्या कमतरतेमुळे'),
    (['macrocytic'], 'large red blood cells, often from low vitamin B12 or folic acid|बड़ी लाल रक्त कोशिकाएँ, अक्सर B12 या फोलिक एसिड की कमी से|मोठ्या लाल रक्तपेशी, बहुधा B12 किंवा फॉलिक ॲसिडच्या कमतरतेमुळे'),
    (['hypochromic'], 'pale red blood cells, often from low iron|फीकी लाल रक्त कोशिकाएँ, अक्सर आयरन की कमी से|फिकट लाल रक्तपेशी, बहुधा लोहाच्या कमतरतेमुळे'),
    (['correlate clinically', 'clinical correlation'], 'your doctor should check this together with your symptoms|डॉक्टर इसे आपके लक्षणों के साथ जाँचें|डॉक्टरांनी हे तुमच्या लक्षणांसोबत तपासावे'),
    (['anaemia', 'anemia'], 'less haemoglobin, "weak blood"|हीमोग्लोबिन की कमी, "खून की कमी"|हिमोग्लोबिनची कमतरता, "रक्ताची कमी"'),
    (['pyrexia', 'febrile'], 'fever|बुखार|ताप'),
    (['afebrile'], 'no fever|बुखार नहीं|ताप नाही'),
    (['tachycardia'], 'fast heartbeat|तेज़ धड़कन|जलद हृदयाचे ठोके'),
    (['bradycardia'], 'slow heartbeat|धीमी धड़कन|मंद हृदयाचे ठोके'),
    (['dyspnoea', 'dyspnea'], 'difficulty in breathing|साँस लेने में तकलीफ़|श्वास घेण्यास त्रास'),
    (['acute'], 'sudden or recent|अचानक या हाल का|अचानक किंवा अलीकडचे'),
    (['chronic'], 'long-lasting|लंबे समय से|दीर्घकाळ चालणारे'),
    (['bilateral'], 'on both sides|दोनों तरफ़|दोन्ही बाजूंना'),
    (['unilateral'], 'on one side|एक तरफ़|एका बाजूला'),
    (['benign'], 'not cancer, not dangerous|कैंसर नहीं, खतरनाक नहीं|कर्करोग नाही, धोकादायक नाही'),
    (['malignant', 'malignancy'], 'cancer|कैंसर|कर्करोग'),
    (['lesion'], 'an abnormal spot or area|असामान्य धब्बा या हिस्सा|असामान्य डाग किंवा भाग'),
    (['inflammation', 'inflammatory'], 'swelling and irritation in the body|शरीर में सूजन और जलन|शरीरात सूज व जळजळ'),
    (['oedema', 'edema'], 'swelling due to fluid|पानी भरने से सूजन|पाणी साचल्यामुळे सूज'),
    (['hepatomegaly'], 'enlarged liver|बढ़ा हुआ लिवर|वाढलेले यकृत'),
    (['splenomegaly'], 'enlarged spleen|बढ़ी हुई तिल्ली|वाढलेली प्लीहा'),
    (['fatty liver', 'hepatic steatosis', 'steatosis'], 'extra fat in the liver|लिवर में ज़्यादा चर्बी|यकृतात जास्त चरबी'),
    (['calculus', 'calculi'], 'stone|पथरी|खडा'),
    (['nephrolithiasis', 'renal calculus', 'renal calculi'], 'kidney stone|गुर्दे की पथरी|मूत्रपिंडातील खडा'),
    (['cholelithiasis', 'gall stones', 'gallstones'], 'stones in the gallbladder|पित्ताशय की पथरी|पित्ताशयातील खडे'),
    (['urinary tract infection', 'uti'], 'infection in the urine passage|पेशाब की नली में संक्रमण|लघवीच्या मार्गात संसर्ग'),
    (['pus cells'], 'a sign of infection|संक्रमण का संकेत|संसर्गाचे लक्षण'),
    (['leukocytosis', 'leucocytosis'], 'high white blood cells, often infection|सफेद कोशिकाएँ ज़्यादा, अक्सर संक्रमण|पांढऱ्या पेशी जास्त, बहुधा संसर्ग'),
    (['leukopenia', 'leucopenia'], 'low white blood cells|सफेद कोशिकाएँ कम|पांढऱ्या पेशी कमी'),
    (['thrombocytopenia'], 'low platelets|प्लेटलेट्स कम|प्लेटलेट्स कमी'),
    (['neutrophilia'], 'high neutrophils, often bacterial infection|न्यूट्रोफिल्स ज़्यादा, अक्सर बैक्टीरियल संक्रमण|न्यूट्रोफिल्स जास्त, बहुधा जिवाणू संसर्ग'),
    (['lymphocytosis'], 'high lymphocytes, often viral infection|लिम्फोसाइट्स ज़्यादा, अक्सर वायरल संक्रमण|लिम्फोसाइट्स जास्त, बहुधा विषाणू संसर्ग'),
    (['eosinophilia'], 'high eosinophils, often allergy or worms|इओसिनोफिल्स ज़्यादा, अक्सर एलर्जी या कीड़े|इओसिनोफिल्स जास्त, बहुधा ॲलर्जी किंवा जंत'),
    (['hyperglycemia', 'hyperglycaemia'], 'high blood sugar|ज़्यादा शुगर|जास्त साखर'),
    (['hypoglycemia', 'hypoglycaemia'], 'low blood sugar|कम शुगर|कमी साखर'),
    (['dyslipidemia', 'dyslipidaemia', 'hyperlipidemia', 'hyperlipidaemia'], 'unhealthy cholesterol or blood fat levels|कोलेस्ट्रॉल या रक्त वसा का असंतुलन|कोलेस्टेरॉल किंवा रक्तातील चरबीचे असंतुलन'),
    (['hypothyroidism'], 'underactive thyroid|कम काम करता थायरॉइड|कमी काम करणारे थायरॉईड'),
    (['hyperthyroidism'], 'overactive thyroid|ज़्यादा काम करता थायरॉइड|जास्त काम करणारे थायरॉईड'),
    (['jaundice', 'icterus'], 'yellow skin or eyes, often a liver problem|त्वचा या आँखें पीली, अक्सर लिवर की समस्या|त्वचा किंवा डोळे पिवळे, बहुधा यकृत समस्या'),
    (['dehydration'], 'too little water in the body|शरीर में पानी की कमी|शरीरात पाण्याची कमतरता'),
    (['gastritis'], 'irritation of the stomach lining (acidity)|पेट की परत में जलन (एसिडिटी)|पोटाच्या आवरणाची जळजळ (ॲसिडिटी)'),
    (['gerd', 'acid reflux'], 'stomach acid coming up into the food pipe|पेट का एसिड ऊपर आना|पोटातील आम्ल वर येणे'),
    (['pneumonia'], 'infection in the lungs|फेफड़ों में संक्रमण|फुफ्फुसांचा संसर्ग'),
    (['bronchitis'], 'swelling of the air tubes in the lungs|फेफड़ों की नलियों में सूजन|फुफ्फुसांच्या नलिकांची सूज'),
    (['asthma'], 'narrow airways causing breathing trouble|सिकुड़ी साँस नलियाँ, साँस में तकलीफ़|अरुंद श्वासनलिका, श्वासाचा त्रास'),
    (['arrhythmia'], 'irregular heartbeat|अनियमित धड़कन|अनियमित हृदयाचे ठोके'),
    (['ischemia', 'ischaemia', 'ischemic', 'ischaemic'], 'poor blood supply|कम रक्त आपूर्ति|कमी रक्तपुरवठा'),
    (['cardiomegaly'], 'enlarged heart|बढ़ा हुआ दिल|वाढलेले हृदय'),
    (['consolidation'], 'part of the lung filled with fluid, often infection|फेफड़े के हिस्से में भराव, अक्सर संक्रमण|फुफ्फुसाचा भाग भरलेला, बहुधा संसर्ग'),
    (['effusion'], 'collection of fluid|पानी का जमाव|द्रव साचणे'),
    (['fracture'], 'broken bone|टूटी हड्डी|हाड मोडणे'),
    (['sprain'], 'stretched or torn ligament|मोच|मुरगळणे'),
    (['no abnormality detected', 'nad'], 'nothing wrong was found|कोई गड़बड़ी नहीं मिली|काहीही बिघाड आढळला नाही'),
    (['within normal limits', 'wnl'], 'normal|सामान्य|सामान्य'),
    (['unremarkable'], 'normal, nothing unusual|सामान्य, कुछ असामान्य नहीं|सामान्य, काही असामान्य नाही'),
    (['non reactive', 'non-reactive', 'nonreactive'], 'test is negative (not found)|जाँच नेगेटिव (नहीं मिला)|तपासणी निगेटिव्ह (आढळले नाही)'),
    (['reactive'], 'test is positive (found)|जाँच पॉज़िटिव (मिला)|तपासणी पॉझिटिव्ह (आढळले)'),
    (['impression'], "the doctor's main conclusion|डॉक्टर का मुख्य निष्कर्ष|डॉक्टरांचा मुख्य निष्कर्ष"),
    (['diagnosis'], 'name of the health problem|बीमारी का नाम|आजाराचे नाव'),
    (['prognosis'], 'expected outcome|आगे क्या होने की संभावना|पुढे काय होण्याची शक्यता'),
    (['c/o'], 'complaining of|शिकायत|तक्रार'),
    (['h/o'], 'history of|पहले से|पूर्वी'),
    (['k/c/o'], 'known case of - already has|पहले से यह बीमारी है|आधीपासून हा आजार आहे'),
    (['o/e'], 'on examination|जाँच करने पर|तपासणीत'),
    (['r/o'], 'check for (rule out)|जाँचें कि है या नहीं|आहे की नाही ते तपासा'),
    (['s/p'], 'after (a surgery or treatment)|के बाद (सर्जरी/इलाज)|नंतर (शस्त्रक्रिया/उपचार)'),
    (['trace'], 'a very small amount|बहुत थोड़ी मात्रा|खूप थोडे प्रमाण'),
    (['nil'], 'none|कुछ नहीं|काहीही नाही'),
]
_UPPER_ONLY = {'dm', 'nad', 'wnl', 'uti', 'gerd'}


def _word_hits(text):
    hits = []
    for terms, meaning in WORDS:
        for term in terms:
            flags = 0 if term in _UPPER_ONLY else re.I
            pattern = term.upper() if term in _UPPER_ONLY else term
            if re.search(r'(?<![A-Za-z/])' + re.escape(pattern) + r'(?![A-Za-z/])', text, flags):
                hits.append((term, terms[0], t(meaning)))
                break
    return hits


# ------------------------------------------------------------------ notes written by the doctor / lab
_NOTE_KEYS = re.compile(r'\b(impression|diagnosis|advice|advised|remarks?|comments?|conclusion|findings?|complaints?|'
                        r'history|note|suggest(?:ed|ion)?|recommend(?:ed)?|correlate|c/o|h/o|k/c/o|o/e|opinion|result)\b', re.I)
_JUNK = re.compile(r'(@|www\.|https?:|\b\d{6,}\b|\bphone\b|\bmobile\b|\btel\b|\bfax\b|\bemail\b|\bpage\s*\d|\bend of report\b|'
                   r'\bcomputer generated\b|\bsignature\b|\bbarcode\b|\buhid\b|\breg(?:istration)?\.?\s*no\b|\blab\s*no\b|'
                   r'\bpatient\s*name\b|\bref(?:erred)?\.?\s*by\b|\bcollected\b|\breceived\b|\breported\b|\bsample\b|\bnabl\b)', re.I)


def _notes(lines, lab_lines, med_lines, word_hits):
    terms = [w[0] for w in word_hits]
    out = []
    for raw in lines:
        line = raw.strip()
        if len(line) < 15 or line in lab_lines or line in med_lines or _JUNK.search(line):
            continue
        words = re.findall(r'[A-Za-z]{2,}', line)
        if len(words) < 3:
            continue
        if not (_NOTE_KEYS.search(line) or any(re.search(r'(?<![A-Za-z/])' + re.escape(tm) + r'(?![A-Za-z/])', line, re.I) for tm in terms)):
            continue
        simple = line
        for term, _, meaning in word_hits:
            simple = re.sub(r'(?<![A-Za-z/])(' + re.escape(term) + r')(?![A-Za-z/])',
                            lambda m: f'{m.group(1)} ({meaning.en})', simple, count=1, flags=re.I)
        out.append({'original': line[:300], 'simple': simple[:420]})
        if len(out) >= 10:
            break
    return out


# ------------------------------------------------------------------ the whole summary
def summarise(text, analysis):
    text = text or ''
    lines = [l for l in re.split(r'[\r\n]+', text) if l.strip()]
    lab_lines = {lv.get('line', '').strip() for lv in analysis.get('labs', [])}
    meds = _medicines(lines)
    med_lines = {m['line'] for m in meds}
    tests = _tests(analysis.get('labs', []))
    readings = _readings(analysis.get('vitals', {}))
    word_hits = _word_hits(text)
    notes = _notes(lines, lab_lines, med_lines, word_hits)
    kinds = _kinds(text.lower(), bool(meds))

    if kinds:
        names = [k for k in kinds]
        title = [', '.join(k.en for k in names), ', '.join(k.hi for k in names), ', '.join(k.mr for k in names)]
    else:
        title = tx('Medical report|मेडिकल रिपोर्ट|वैद्यकीय अहवाल')

    normal = sum(1 for x in tests if x['flag'] == 'N')
    off = [x for x in tests if x['flag'] in ('H', 'L')]
    unknown = sum(1 for x in tests if x['flag'] == '?')
    alerts = [r for r in readings if r['level'] == 'alert']
    warns = [r for r in readings if r['level'] == 'warn']

    if tests:
        en = f'This report has {len(tests)} test result{"s" if len(tests) != 1 else ""}. {normal} {"is" if normal == 1 else "are"} normal'
        hi = f'इस रिपोर्ट में {len(tests)} जाँच परिणाम हैं। {normal} सामान्य हैं'
        mr = f'या अहवालात {len(tests)} तपासणी निकाल आहेत. {normal} सामान्य आहेत'
        if off:
            en += f' and {len(off)} {"is" if len(off) == 1 else "are"} outside the normal range'
            hi += f' और {len(off)} सामान्य सीमा से बाहर हैं'
            mr += f' आणि {len(off)} सामान्य मर्यादेबाहेर आहेत'
        en += '.'; hi += '।'; mr += '.'
        if unknown:
            en += f' {unknown} could not be compared because no normal range was given.'
            hi += f' {unknown} की तुलना नहीं हो सकी क्योंकि सामान्य सीमा नहीं दी गई।'
            mr += f' {unknown} ची तुलना करता आली नाही कारण सामान्य मर्यादा दिलेली नाही.'
        overview = [en, hi, mr]
    elif notes or meds or readings:
        overview = tx('This report has written notes, readings or medicines. Each one is explained below.|इस रिपोर्ट में लिखे नोट्स, माप या दवाइयाँ हैं। हर एक नीचे समझाया गया है।|या अहवालात लिहिलेल्या नोंदी, मोजमाप किंवा औषधे आहेत. प्रत्येक खाली समजावले आहे.')
    else:
        overview = tx('We could not find clear test results in this report. You can still save it and show it to your doctor.|इस रिपोर्ट में साफ़ जाँच परिणाम नहीं मिले। आप इसे सेव करके डॉक्टर को दिखा सकते हैं।|या अहवालात स्पष्ट तपासणी निकाल आढळले नाहीत. तुम्ही तो जतन करून डॉक्टरांना दाखवू शकता.')

    if any(x['serious'] for x in tests) or alerts:
        level = 'urgent'
        action = tx('Some results are far from normal. Please show this report to a doctor today.|कुछ परिणाम सामान्य से बहुत दूर हैं। कृपया आज ही यह रिपोर्ट डॉक्टर को दिखाएँ।|काही निकाल सामान्यपेक्षा खूप वेगळे आहेत. कृपया आजच हा अहवाल डॉक्टरांना दाखवा.')
    elif off or warns:
        level = 'attention'
        action = tx('Some results are outside the normal range. Show this report to your doctor soon. Do not start or stop any medicine on your own.|कुछ परिणाम सामान्य सीमा से बाहर हैं। जल्द ही यह रिपोर्ट डॉक्टर को दिखाएँ। अपने आप कोई दवा शुरू या बंद न करें।|काही निकाल सामान्य मर्यादेबाहेर आहेत. लवकरच हा अहवाल डॉक्टरांना दाखवा. स्वतःहून कोणतेही औषध सुरू किंवा बंद करू नका.')
    elif tests or readings:
        level = 'ok'
        action = tx('Everything we could check looks normal. Keep this report safe for your records.|जो कुछ जाँचा जा सका वह सामान्य है। यह रिपोर्ट संभाल कर रखें।|जे तपासता आले ते सर्व सामान्य आहे. हा अहवाल जपून ठेवा.')
    else:
        level = 'info'
        action = tx('If you have any questions about this report, ask your doctor.|इस रिपोर्ट के बारे में कोई सवाल हो तो डॉक्टर से पूछें।|या अहवालाबद्दल काही प्रश्न असल्यास डॉक्टरांना विचारा.')

    return {
        'title': title,
        'details': _details(lines),
        'overview': overview,
        'tests': tests,
        'readings': readings,
        'medicines': meds,
        'notes': notes,
        'words': [{'term': w[1], 'meaning': w[2].json()} for w in word_hits],
        'level': level,
        'action': action,
    }
