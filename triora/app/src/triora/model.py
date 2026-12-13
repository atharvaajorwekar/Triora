"""Core clinical data model and the explainable rule engine.

Every text is a Tx holding English, Hindi and Marathi. Urgency levels:
0 home care, 1 routine doctor visit, 2 urgent, 3 emergency.
"""
from dataclasses import dataclass, field

LV_HOME, LV_ROUTINE, LV_URGENT, LV_EMERGENCY = 0, 1, 2, 3


@dataclass(frozen=True)
class Tx:
    en: str
    hi: str
    mr: str

    def json(self):
        return [self.en, self.hi, self.mr]


def t(s):
    """Build a Tx from 'English|हिंदी|मराठी'."""
    if isinstance(s, Tx):
        return s
    p = [x.strip() for x in s.split('|')]
    en = p[0]
    return Tx(en, p[1] if len(p) > 1 else en, p[2] if len(p) > 2 else en)


@dataclass
class Opt:
    label: Tx
    level: int = 0
    reason: Tx = None
    hints: dict = field(default_factory=dict)
    is_none: bool = False

    def json(self):
        return {'label': self.label.json(), 'level': self.level, 'isNone': self.is_none}


def o(label, lv=0, r=None, h=None):
    return Opt(t(label), lv, t(r) if r else None, dict(h or {}))


def noneOpt():
    return Opt(t('None of these|इनमें से कोई नहीं|यापैकी काहीही नाही'), is_none=True)


class Q:
    def __init__(self, id, text, opts, help=None, multi=False):
        self.id = id
        self.text = t(text)
        self.opts = opts
        self.help = t(help) if help else None
        self.multi = multi

    def json(self):
        return {'id': self.id, 'text': self.text.json(), 'help': self.help.json() if self.help else None,
                'multi': self.multi, 'opts': [x.json() for x in self.opts]}


class Expl:
    def __init__(self, id, name, desc):
        self.id = id
        self.name = t(name)
        self.desc = t(desc)

    def json(self):
        return {'id': self.id, 'name': self.name.json(), 'desc': self.desc.json()}


class Module:
    def __init__(self, id, icon, name, desc, questions, defaultExpl, selfCare, avoid, warning, consult):
        self.id = id
        self.icon = icon
        self.name = t(name)
        self.desc = t(desc)
        self.questions = questions
        self.default_expl = defaultExpl
        self.self_care = [t(x) for x in selfCare]
        self.avoid = [t(x) for x in avoid]
        self.warning = [t(x) for x in warning]
        self.consult = t(consult)

    def json(self):
        return {
            'id': self.id, 'icon': self.icon, 'name': self.name.json(), 'desc': self.desc.json(),
            'questions': [q.json() for q in self.questions],
            'selfCare': [x.json() for x in self.self_care], 'avoid': [x.json() for x in self.avoid],
            'warning': [x.json() for x in self.warning], 'consult': self.consult.json(),
        }


class SymptomCategory:
    def __init__(self, id, name):
        self.id = id
        self.name = t(name)

    def json(self):
        return {'id': self.id, 'name': self.name.json()}


class Symptom:
    def __init__(self, id, cat, name, level=0, r=None, hints=None, module=None, keywords=None):
        self.id = id
        self.cat = cat
        self.name = t(name)
        self.level = level
        self.reason = t(r) if r else None
        self.hints = dict(hints or {})
        self.module = module
        self.keywords = list(keywords or [])

    def json(self):
        return {'id': self.id, 'cat': self.cat, 'name': self.name.json(), 'level': self.level,
                'module': self.module, 'keywords': self.keywords}


class LabInfo:
    def __init__(self, aliases, about, high, low):
        self.aliases = aliases
        self.about = t(about)
        self.high = t(high)
        self.low = t(low)


# ---------------------------------------------------------------- common questions
def onsetQ():
    return Q('onset', 'How did it start?|यह कैसे शुरू हुआ?|हे कसे सुरू झाले?', [
        o('Suddenly|अचानक|अचानक'),
        o('Gradually|धीरे-धीरे|हळूहळू'),
    ])


def durationQ(opts):
    return Q('duration', 'How long have you had this?|यह कितने समय से है?|हे किती काळापासून आहे?', opts)


def severityQ(severeLevel=LV_ROUTINE):
    return Q('severity', 'How bad is it right now?|अभी यह कितना गंभीर है?|सध्या हे किती तीव्र आहे?', [
        o('Mild - daily activities are normal|हल्का - रोज़ के काम सामान्य हैं|सौम्य - रोजची कामे सुरळीत आहेत'),
        o('Moderate - some activities are affected|मध्यम - कुछ काम प्रभावित हैं|मध्यम - काही कामांवर परिणाम होतो'),
        o('Severe - unable to do usual activities|गंभीर - सामान्य काम नहीं कर पा रहे|तीव्र - नेहमीची कामे करता येत नाहीत',
          lv=severeLevel,
          r='Severe symptoms should be checked by a doctor.|गंभीर लक्षणों की जाँच डॉक्टर से करानी चाहिए।|तीव्र लक्षणांची तपासणी डॉक्टरांकडून करून घ्यावी.'),
    ], help='Choose the option closest to how you feel.|जो विकल्प आपकी स्थिति के सबसे करीब हो, उसे चुनें।|तुमच्या स्थितीच्या सर्वात जवळचा पर्याय निवडा.')


_RISK = ('Your health background raises the chance of complications, so a doctor check is advised.|'
         'आपकी स्वास्थ्य पृष्ठभूमि से जटिलता का खतरा बढ़ता है, इसलिए डॉक्टर से जाँच की सलाह है।|'
         'तुमच्या आरोग्य पार्श्वभूमीमुळे गुंतागुंतीचा धोका वाढतो, म्हणून डॉक्टरांकडून तपासणीचा सल्ला आहे.')


def riskQ():
    return Q('risk', 'Do any of these apply to you?|क्या इनमें से कुछ आप पर लागू होता है?|यापैकी काही तुम्हाला लागू होते का?', [
        o('Age 65 or older|आयु 65 वर्ष या अधिक|वय 65 किंवा अधिक', lv=1, r=_RISK),
        o('Pregnant|गर्भवती|गर्भवती', lv=1, r=_RISK),
        o('Diabetes|मधुमेह (डायबिटीज़)|मधुमेह (डायबेटिस)', lv=1, r=_RISK),
        o('Heart, kidney, liver or lung disease|हृदय, गुर्दा, यकृत या फेफड़ों की बीमारी|हृदय, मूत्रपिंड, यकृत किंवा फुफ्फुसाचा आजार', lv=1, r=_RISK),
        o('Weak immunity (cancer treatment, HIV, long-term steroids)|कमज़ोर रोग-प्रतिरोधक क्षमता (कैंसर उपचार, HIV, लंबे समय तक स्टेरॉयड)|कमकुवत रोगप्रतिकारशक्ती (कर्करोग उपचार, HIV, दीर्घकाळ स्टेरॉइड)', lv=1, r=_RISK),
        noneOpt(),
    ], multi=True, help='This helps judge the risk of complications.|इससे जटिलता के खतरे का अनुमान लगाने में मदद मिलती है।|यामुळे गुंतागुंतीच्या धोक्याचा अंदाज घेण्यास मदत होते.')


# ---------------------------------------------------------------- rule engine
def evaluate_answers(answers, questions, default_expl, dictionary, extra_hints=None, base_level=0, base_reasons=None):
    """answers: {question_id: [option indexes]} -> (level, [Tx reasons], [Expl])"""
    level = base_level
    reasons = list(base_reasons or [])
    seen = {r.en for r in reasons}
    score = dict(extra_hints or {})
    for q in questions:
        for i in answers.get(q.id, []) or []:
            if not isinstance(i, int) or i < 0 or i >= len(q.opts):
                continue
            op = q.opts[i]
            level = max(level, op.level)
            if op.reason is not None and op.reason.en not in seen:
                seen.add(op.reason.en)
                reasons.append(op.reason)
            for k, w in op.hints.items():
                score[k] = score.get(k, 0) + w
    ranked = sorted([(k, v) for k, v in score.items() if v > 0 and k in dictionary], key=lambda kv: -kv[1])
    possible = [dictionary[k] for k, _ in ranked[:3]]
    if not possible and default_expl in dictionary:
        possible.append(dictionary[default_expl])
    return level, reasons, possible
