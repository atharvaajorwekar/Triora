"""Adult assessments: focused modules and the general symptom checker."""
from .adult_modules import ADULT_MODULES
from .explanations import EXPLANATIONS
from .model import evaluate_answers, t
from .symptoms import GENERIC_SELF_CARE, SYMPTOMS, symptom_checker_questions

MODULES = {m.id: m for m in ADULT_MODULES}
SYMPTOM_BY_ID = {s.id: s for s in SYMPTOMS}
_CHECKER_QUESTIONS = symptom_checker_questions()

NEXT_STEPS = {
    3: t('Call emergency services (112) or go to the nearest emergency department now. Do not wait to see if symptoms improve.|अभी आपातकालीन सेवा (112) को कॉल करें या नज़दीकी आपातकालीन विभाग जाएँ। लक्षण सुधरने का इंतज़ार न करें।|आत्ता आपत्कालीन सेवेला (112) कॉल करा किंवा जवळच्या आपत्कालीन विभागात जा. लक्षणे सुधारण्याची वाट पाहू नका.'),
    2: t('See a doctor or visit a hospital today, within the next few hours.|आज ही, अगले कुछ घंटों में डॉक्टर या अस्पताल जाएँ।|आजच, पुढील काही तासांत डॉक्टर किंवा रुग्णालयात जा.'),
    1: t('Book a routine doctor visit within the next 1-3 days, and keep monitoring at home meanwhile.|अगले 1-3 दिनों में डॉक्टर से मिलें, तब तक घर पर निगरानी रखें।|पुढील 1-3 दिवसांत डॉक्टरांना भेटा, तोपर्यंत घरी लक्ष ठेवा.'),
    0: t('Home care is reasonable for now. Reassess if symptoms change, get worse, or do not improve in 2-3 days.|अभी घर पर देखभाल उचित है। लक्षण बदलें, बिगड़ें या 2-3 दिन में न सुधरें तो फिर से जाँचें।|सध्या घरगुती काळजी योग्य आहे. लक्षणे बदलल्यास, बिघडल्यास किंवा 2-3 दिवसांत न सुधारल्यास पुन्हा तपासा.'),
}

OUTCOME = {
    3: t('Your answers include signs of a possible emergency.|आपके उत्तरों में संभावित आपातकाल के संकेत हैं।|तुमच्या उत्तरांमध्ये संभाव्य आपत्कालीन लक्षणे आहेत.'),
    2: t('Your symptoms need medical attention today.|आपके लक्षणों को आज डॉक्टरी ध्यान चाहिए।|तुमच्या लक्षणांना आज वैद्यकीय लक्ष हवे.'),
    1: t('Your symptoms should be checked by a doctor, but this is not an emergency.|आपके लक्षणों की डॉक्टर से जाँच होनी चाहिए, पर यह आपातकाल नहीं है।|तुमच्या लक्षणांची डॉक्टरांकडून तपासणी व्हावी, पण हे आपत्कालीन नाही.'),
    0: t('Your symptoms can usually be managed safely at home.|आपके लक्षण आमतौर पर घर पर सुरक्षित रूप से संभाले जा सकते हैं।|तुमची लक्षणे सहसा घरी सुरक्षितपणे हाताळता येतात.'),
}

URGENCY_EN = ['Home care', 'Routine doctor visit', 'Urgent medical attention', 'Emergency']


def _questions(module_id):
    m = MODULES.get(module_id) if module_id else None
    return m, (m.questions if m else _CHECKER_QUESTIONS)


def _clean_answers(raw):
    out = {}
    for k, v in (raw or {}).items():
        out[str(k)] = [int(x) for x in (v or [])]
    return out


def evaluate(module_id, symptom_ids, raw_answers):
    """Returns a JSON-ready result dict (all texts in en/hi/mr)."""
    answers = _clean_answers(raw_answers)
    m, questions = _questions(module_id)
    symptoms = [SYMPTOM_BY_ID[s] for s in (symptom_ids or []) if s in SYMPTOM_BY_ID]
    if m:
        level, reasons, possible = evaluate_answers(answers, questions, m.default_expl, EXPLANATIONS)
    else:
        base, base_reasons, hints = 0, [], {}
        for s in symptoms:
            base = max(base, s.level)
            if s.reason and all(r.en != s.reason.en for r in base_reasons):
                base_reasons.append(s.reason)
            for k, w in s.hints.items():
                hints[k] = hints.get(k, 0) + w
        level, reasons, possible = evaluate_answers(answers, questions, '', EXPLANATIONS,
                                                    extra_hints=hints, base_level=base, base_reasons=base_reasons)
    self_care = m.self_care if m else [t(x) for x in GENERIC_SELF_CARE]
    avoid = m.avoid if m else []
    warning = m.warning if m else []
    related = []
    if not m:
        for s in symptoms:
            if s.module and s.module not in related:
                related.append(s.module)
    title_en = m.name.en if m else 'Symptom check'
    next_steps = [NEXT_STEPS[level]] + ([m.consult] if m else [])

    # English report sections (used for the PDF report).
    qa = []
    for q in questions:
        sel = [i for i in answers.get(q.id, []) if 0 <= i < len(q.opts)]
        if sel:
            qa.append(f"{q.text.en} - {'; '.join(q.opts[i].label.en for i in sel)}")
    sections = []
    if symptoms:
        sections.append({'title': 'Symptoms reported', 'items': [s.name.en for s in symptoms]})
    sections += [
        {'title': 'Answers given', 'items': qa},
        {'title': 'Possible explanations (not a diagnosis)', 'items': [f'{e.name.en}: {e.desc.en}' for e in possible]},
        {'title': 'Why this recommendation',
         'items': [r.en for r in reasons] or ['No warning signs or risk factors were reported.']},
        {'title': 'Recommended next steps', 'items': [x.en for x in next_steps]},
    ]
    if warning:
        sections.append({'title': 'Seek urgent care if you notice', 'items': [x.en for x in warning]})
    if level <= 1:
        sections.append({'title': 'Self-care guidance', 'items': [x.en for x in self_care]})
    if avoid:
        sections.append({'title': 'Things to avoid', 'items': [x.en for x in avoid]})

    if m:
        record_title = title_en
    else:
        record_title = f"{title_en}: {', '.join(s.name.en for s in symptoms[:3])}"

    return {
        'level': level,
        'outcome': OUTCOME[level].json(),
        'nextSteps': [x.json() for x in next_steps],
        'reasons': [r.json() for r in reasons],
        'possible': [e.json() for e in possible],
        'selfCare': [x.json() for x in self_care],
        'avoid': [x.json() for x in avoid],
        'warning': [x.json() for x in warning],
        'related': related,
        'recordTitle': record_title,
        'report': {'title': title_en, 'outcome': OUTCOME[level].en, 'sections': sections},
    }


HEALTH_TIPS = [t(x) for x in [
    'Drink water regularly through the day - thirst is a late sign of dehydration.|दिन भर नियमित पानी पिएँ - प्यास पानी की कमी का देर से आने वाला संकेत है।|दिवसभर नियमित पाणी प्या - तहान हे निर्जलीकरणाचे उशिरा येणारे लक्षण आहे.',
    'Wash hands with soap for 20 seconds before eating and after using the toilet.|खाने से पहले और शौच के बाद 20 सेकंड साबुन से हाथ धोएँ।|जेवणापूर्वी आणि शौचानंतर 20 सेकंद साबणाने हात धुवा.',
    'A 30-minute walk on most days helps your heart, sugar and mood.|ज़्यादातर दिनों 30 मिनट की सैर हृदय, शुगर और मन के लिए अच्छी है।|बहुतेक दिवशी 30 मिनिटे चालणे हृदय, साखर आणि मनासाठी चांगले.',
    'Take medicines exactly as prescribed and finish the full course when advised.|दवाएँ बताए अनुसार लें और सलाह हो तो पूरा कोर्स करें।|औषधे सांगितल्याप्रमाणे घ्या आणि सल्ल्यानुसार पूर्ण कोर्स करा.',
    'Aim for 7-8 hours of sleep - it supports immunity and concentration.|7-8 घंटे की नींद लें - यह रोग-प्रतिरोधक क्षमता और एकाग्रता बढ़ाती है।|7-8 तास झोप घ्या - रोगप्रतिकारशक्ती आणि एकाग्रता वाढते.',
    'Fill half your plate with vegetables and fruits.|अपनी थाली का आधा हिस्सा सब्ज़ियों और फलों से भरें।|ताटाचा अर्धा भाग भाज्या आणि फळांनी भरा.',
    'Check your blood pressure at least once a year after age 30.|30 वर्ष के बाद साल में कम से कम एक बार BP जाँचें।|30 वर्षांनंतर वर्षातून किमान एकदा रक्तदाब तपासा.',
    'Keep an updated list of your medicines and allergies to show any doctor.|अपनी दवाओं और एलर्जी की ताज़ा सूची डॉक्टर को दिखाने के लिए रखें।|तुमच्या औषधांची व ॲलर्जीची अद्ययावत यादी डॉक्टरांना दाखवण्यासाठी ठेवा.',
    'Use mosquito nets and remove standing water to prevent dengue and malaria.|डेंगू-मलेरिया से बचने के लिए मच्छरदानी लगाएँ, जमा पानी हटाएँ।|डेंग्यू-मलेरिया टाळण्यासाठी मच्छरदाणी वापरा, साचलेले पाणी काढा.',
    'Take short screen breaks: every 20 minutes, look 20 feet away for 20 seconds.|हर 20 मिनट में 20 सेकंड के लिए 20 फ़ुट दूर देखें।|दर 20 मिनिटांनी 20 सेकंद 20 फूट दूर पाहा.',
]]


def content_json():
    """Everything the UI needs to draw the assessment screens."""
    from .symptoms import SYMPTOM_CATEGORIES
    return {
        'modules': [m.json() for m in ADULT_MODULES],
        'symptomCategories': [c.json() for c in SYMPTOM_CATEGORIES],
        'symptoms': [s.json() for s in SYMPTOMS],
        'checkerQuestions': [q.json() for q in _CHECKER_QUESTIONS],
        'healthTips': [x.json() for x in HEALTH_TIPS],
    }
