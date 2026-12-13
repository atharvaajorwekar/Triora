"""Paediatric (2-59 months) assessment based on WHO IMCI chart booklet rules.
Intended for trained health workers and caregivers working with them."""
from .model import t

FIELDS = {
    'ageMonths': 12, 'sex': 'male', 'weightKg': None, 'heightCm': None, 'tempC': None, 'heartRate': None,
    'respRate': None, 'spo2': None, 'muacMm': None, 'unableToDrink': False, 'vomitsEverything': False,
    'convulsions': False, 'lethargic': False, 'cough': False, 'coughDays': 0, 'chestIndrawing': False,
    'stridor': False, 'wheeze': False, 'diarrhoea': False, 'diarrhoeaDays': 0, 'bloodInStool': False,
    'sunkenEyes': False, 'restless': False, 'drinksEagerly': False, 'drinksPoorly': False, 'skinPinch': 'normal',
    'fever': False, 'feverDays': 0, 'stiffNeck': False, 'malariaRisk': 'no', 'rdt': 'not_done',
    'measlesRash': False, 'oedema': False,
}


class In:
    def __init__(self, d):
        for k, default in FIELDS.items():
            v = (d or {}).get(k, default)
            if v is None:
                setattr(self, k, None)
            elif isinstance(default, bool):
                setattr(self, k, v is True)
            elif isinstance(default, int) and not isinstance(default, bool):
                setattr(self, k, int(v))
            elif k in ('weightKg', 'heightCm', 'tempC', 'muacMm'):
                setattr(self, k, float(v))
            elif k in ('heartRate', 'respRate', 'spo2'):
                setattr(self, k, int(v))
            else:
                setattr(self, k, v)

    @property
    def any_danger(self):
        return self.unableToDrink or self.vomitsEverything or self.convulsions or self.lethargic


class C:
    def __init__(self, name, sev, treatment=(), tests=(), home=(), follow=None):
        self.name, self.sev = name, sev
        self.treatment, self.tests, self.home, self.follow = list(treatment), list(tests), list(home), follow

    def json(self):
        return {'name': self.name.json(), 'sev': self.sev, 'treatment': [x.json() for x in self.treatment],
                'tests': [x.json() for x in self.tests], 'home': [x.json() for x in self.home],
                'followUpDays': self.follow}


def _r(v):
    if v >= 100:
        return str(round(v))
    return f'{v:.1f}' if v < 10 else f'{v:.0f}'


# Approximate WHO Child Growth Standards weight-for-age points: month -> (-3SD, -2SD, median). Screening only.
_WFA = {
    'male': {0: (2.1, 2.5, 3.3), 6: (5.7, 6.4, 7.9), 12: (6.9, 7.7, 9.6), 24: (8.6, 9.7, 12.2),
             36: (10.0, 11.3, 14.3), 48: (11.2, 12.7, 16.3), 60: (12.4, 14.1, 18.3)},
    'female': {0: (2.0, 2.4, 3.2), 6: (5.1, 5.7, 7.3), 12: (6.3, 7.0, 8.9), 24: (8.1, 9.0, 11.5),
               36: (9.6, 10.8, 13.9), 48: (10.9, 12.3, 16.1), 60: (12.1, 13.7, 18.2)},
}


def _wfa(age, sex):
    table = _WFA['female' if sex == 'female' else 'male']
    keys = sorted(table)
    a = max(0, min(60, age))
    for k0, k1 in zip(keys, keys[1:]):
        if k0 <= a <= k1:
            f = (a - k0) / (k1 - k0)
            return [table[k0][j] + (table[k1][j] - table[k0][j]) * f for j in range(3)]
    return list(table[60])


def assess_child(data):
    x = In(data)
    items, reasoning, diff, vitals = [], [], [], []
    w = x.weightKg
    age = x.ageMonths
    need_weight = t('Enter weight to calculate the dose.|खुराक के लिए वज़न दर्ज करें।|डोससाठी वजन नोंदवा.')

    def amox():
        if w is None:
            return need_weight
        mg = round(40 * w / 125) * 125
        return t(f'Amoxicillin about {mg} mg (40 mg/kg) twice daily for 5 days.|अमोक्सिसिलिन लगभग {mg} mg (40 mg/kg) दिन में दो बार, 5 दिन।|अमॉक्सिसिलिन सुमारे {mg} mg (40 mg/kg) दिवसातून दोनदा, 5 दिवस.')

    def para():
        if w is None:
            return need_weight
        mg = round(15 * w)
        return t(f'Paracetamol about {mg} mg (15 mg/kg) every 6 hours if temperature is 38.5°C or above (maximum 4 doses in 24 hours).|पैरासिटामोल लगभग {mg} mg (15 mg/kg) हर 6 घंटे, यदि तापमान 38.5°C या अधिक (24 घंटे में अधिकतम 4 खुराक)।|पॅरासिटामॉल सुमारे {mg} mg (15 mg/kg) दर 6 तासांनी, तापमान 38.5°C किंवा अधिक असल्यास (24 तासांत जास्तीत जास्त 4 डोस).')

    def zinc():
        if age < 6:
            return t('Zinc 10 mg once daily for 10-14 days.|ज़िंक 10 mg दिन में एक बार, 10-14 दिन।|झिंक 10 mg दिवसातून एकदा, 10-14 दिवस.')
        return t('Zinc 20 mg once daily for 10-14 days.|ज़िंक 20 mg दिन में एक बार, 10-14 दिन।|झिंक 20 mg दिवसातून एकदा, 10-14 दिवस.')

    feed = t('Continue breastfeeding and feeding; give extra fluids.|स्तनपान और भोजन जारी रखें; अतिरिक्त तरल दें।|स्तनपान व आहार सुरू ठेवा; जास्त द्रव द्या.')
    return_now = t('Return immediately if the child cannot drink, becomes sicker, or develops fever or fast breathing.|बच्चा पी न सके, ज़्यादा बीमार हो, बुखार या तेज़ साँस हो तो तुरंत लौटें।|मूल पिऊ शकत नसल्यास, अधिक आजारी झाल्यास, ताप किंवा जलद श्वास आल्यास त्वरित परत या.')
    refer = t('Refer URGENTLY to hospital. Give first dose of pre-referral treatment as per protocol.|तुरंत अस्पताल रेफ़र करें। प्रोटोकॉल अनुसार रेफ़रल से पहले पहली खुराक दें।|तातडीने रुग्णालयात पाठवा. प्रोटोकॉलनुसार पाठवण्यापूर्वी पहिला डोस द्या.')

    # General danger signs
    if x.any_danger:
        items.append(C(t('General danger sign present|सामान्य खतरे का संकेत मौजूद|सामान्य धोक्याचे लक्षण आहे'), 2,
                       treatment=[refer, t('Keep the child warm; if able to drink, continue breastfeeding or ORS on the way.|बच्चे को गर्म रखें; पी सके तो रास्ते में स्तनपान या ORS जारी रखें।|मुलाला उबदार ठेवा; पिऊ शकत असल्यास वाटेत स्तनपान किंवा ORS सुरू ठेवा.')]))
        reasoning.append(t('A general danger sign (unable to drink, vomits everything, convulsions or lethargy) means the child needs urgent referral.|सामान्य खतरे का संकेत (पी न पाना, सब उल्टी, दौरे या सुस्ती) होने पर तुरंत रेफ़रल ज़रूरी है।|सामान्य धोक्याचे लक्षण (पिता न येणे, सर्व उलटी, झटके किंवा सुस्ती) असल्यास तातडीने पाठवणे आवश्यक.'))

    # Cough or difficult breathing
    if x.cough:
        limit = 60 if age < 2 else (50 if age < 12 else 40)
        fast = x.respRate is not None and x.respRate >= limit
        low_sat = x.spo2 is not None and x.spo2 < 90
        if x.respRate is not None:
            reasoning.append(t(f'Respiratory rate {x.respRate}/min; fast breathing for this age is {limit}/min or more.|श्वसन दर {x.respRate}/मिनट; इस आयु में तेज़ साँस {limit}/मिनट या अधिक।|श्वसन दर {x.respRate}/मिनिट; या वयात जलद श्वास {limit}/मिनिट किंवा अधिक.'))
        if x.any_danger or x.stridor or low_sat:
            items.append(C(t('Severe pneumonia or very severe disease|गंभीर निमोनिया या अति गंभीर रोग|तीव्र न्यूमोनिया किंवा अतिगंभीर आजार'), 2,
                           treatment=[refer, t('Give oxygen if available and SpO2 is below 90%.|उपलब्ध हो और SpO2 90% से कम हो तो ऑक्सीजन दें।|उपलब्ध असल्यास व SpO2 90% पेक्षा कमी असल्यास ऑक्सिजन द्या.')],
                           tests=[t('Chest X-ray and pulse oximetry at the referral facility.|रेफ़रल केंद्र पर छाती का एक्स-रे और पल्स ऑक्सीमेट्री।|संदर्भ केंद्रात छातीचा एक्स-रे व पल्स ऑक्सिमेट्री.')]))
            if low_sat:
                reasoning.append(t('SpO2 below 90% indicates low oxygen.|SpO2 90% से कम - ऑक्सीजन कम।|SpO2 90% पेक्षा कमी - ऑक्सिजन कमी.'))
            if x.stridor:
                reasoning.append(t('Stridor in a calm child is a sign of severe illness.|शांत बच्चे में स्ट्राइडर गंभीर बीमारी का संकेत।|शांत मुलात स्ट्रायडर गंभीर आजाराचे लक्षण.'))
        elif fast or x.chestIndrawing:
            items.append(C(t('Pneumonia|निमोनिया|न्यूमोनिया'), 1,
                           treatment=[amox(), t('Soothe the throat and relieve cough with a safe remedy (e.g. warm fluids).|गले को सुरक्षित उपाय से आराम दें (जैसे गुनगुने तरल)।|सुरक्षित उपायाने घसा शांत करा (उदा. कोमट द्रव).')],
                           home=[feed, return_now], follow=3))
            if x.chestIndrawing:
                reasoning.append(t('Chest indrawing with cough is classified as pneumonia (IMCI 2014).|खाँसी के साथ छाती धँसना निमोनिया माना जाता है (IMCI 2014)।|खोकल्यासह छाती आत ओढली जाणे न्यूमोनिया मानले जाते (IMCI 2014).'))
            diff.append(t('Pneumonia vs bronchiolitis (wheeze in infants) vs asthma (recurrent wheeze).|निमोनिया बनाम ब्रोंकियोलाइटिस (शिशु में सीटी) बनाम दमा (बार-बार सीटी)।|न्यूमोनिया विरुद्ध ब्राँकिओलायटिस (बाळात शिट्टी) विरुद्ध दमा (वारंवार शिट्टी).'))
        else:
            items.append(C(t('Cough or cold - no pneumonia|खाँसी या ज़ुकाम - निमोनिया नहीं|खोकला किंवा सर्दी - न्यूमोनिया नाही'), 0,
                           home=[t('Soothe the throat with warm fluids; keep the nose clear.|गुनगुने तरल से गले को आराम; नाक साफ़ रखें।|कोमट द्रवाने घसा शांत करा; नाक स्वच्छ ठेवा.'), feed, return_now],
                           follow=None if x.coughDays >= 14 else 5))
        if x.coughDays >= 14:
            items.append(C(t('Cough for 14 days or more|14 दिन या अधिक खाँसी|14 दिवस किंवा अधिक खोकला'), 1,
                           tests=[t('Refer for assessment for TB, asthma or other causes.|टीबी, दमा या अन्य कारणों की जाँच हेतु रेफ़र करें।|टीबी, दमा किंवा इतर कारणांच्या तपासणीसाठी पाठवा.')]))
        if x.wheeze:
            diff.append(t('Wheeze: consider bronchiolitis or asthma; a trial of a rapid-acting bronchodilator may be given by a clinician.|सीटी: ब्रोंकियोलाइटिस या दमा पर विचार; चिकित्सक ब्रोंकोडाइलेटर आज़मा सकते हैं।|शिट्टी: ब्राँकिओलायटिस किंवा दम्याचा विचार; डॉक्टर ब्राँकोडायलेटर देऊन पाहू शकतात.'))

    # Diarrhoea
    if x.diarrhoea:
        severe = sum([x.lethargic, x.sunkenEyes, x.drinksPoorly or x.unableToDrink, x.skinPinch == 'very_slow'])
        some = sum([x.sunkenEyes, x.restless, x.drinksEagerly, x.skinPinch == 'slow'])
        if severe >= 2:
            dehydration = 'severe'
            items.append(C(t('Severe dehydration|गंभीर निर्जलीकरण|तीव्र निर्जलीकरण'), 2, treatment=[
                t('Give fluids for severe dehydration (Plan C) - IV Ringer lactate at a facility; refer urgently if not possible.|गंभीर निर्जलीकरण का उपचार (प्लान C) - केंद्र पर IV रिंगर लैक्टेट; संभव न हो तो तुरंत रेफ़र।|तीव्र निर्जलीकरणाचे उपचार (प्लॅन C) - केंद्रात IV रिंगर लॅक्टेट; शक्य नसल्यास तातडीने पाठवा.'),
                t('If referring, give ORS sips on the way and continue breastfeeding.|रेफ़र करते समय रास्ते में ORS और स्तनपान जारी रखें।|पाठवताना वाटेत ORS व स्तनपान सुरू ठेवा.')]))
            reasoning.append(t('Two or more signs of severe dehydration were recorded.|गंभीर निर्जलीकरण के दो या अधिक लक्षण दर्ज हुए।|तीव्र निर्जलीकरणाची दोन किंवा अधिक लक्षणे नोंदवली.'))
        elif some >= 2:
            dehydration = 'some'
            if w is None:
                ors = need_weight
            else:
                ml = round(75 * w)
                ors = t(f'Give about {ml} ml ORS over 4 hours (Plan B, 75 ml/kg).|4 घंटे में लगभग {ml} ml ORS दें (प्लान B, 75 ml/kg)।|4 तासांत सुमारे {ml} ml ORS द्या (प्लॅन B, 75 ml/kg).')
            items.append(C(t('Some dehydration|कुछ निर्जलीकरण|काही निर्जलीकरण'), 1, treatment=[ors, zinc()], home=[feed, return_now], follow=5))
            reasoning.append(t('Two or more signs of some dehydration were recorded.|कुछ निर्जलीकरण के दो या अधिक लक्षण दर्ज हुए।|काही निर्जलीकरणाची दोन किंवा अधिक लक्षणे नोंदवली.'))
        else:
            dehydration = 'none'
            items.append(C(t('Diarrhoea with no dehydration|बिना निर्जलीकरण के दस्त|निर्जलीकरणाशिवाय जुलाब'), 0, treatment=[
                t('Plan A: give ORS after each loose stool - 50-100 ml (under 2 years) or 100-200 ml (2 years and over).|प्लान A: हर दस्त के बाद ORS - 50-100 ml (2 साल से कम) या 100-200 ml (2 साल व अधिक)।|प्लॅन A: प्रत्येक जुलाबानंतर ORS - 50-100 ml (2 वर्षांखाली) किंवा 100-200 ml (2 वर्षे व अधिक).'),
                zinc()], home=[feed, return_now], follow=5))
        if x.diarrhoeaDays >= 14:
            if dehydration == 'none':
                items.append(C(t('Persistent diarrhoea|लगातार दस्त|सततचे जुलाब'), 1,
                               treatment=[zinc(), t('Give extra feeding advice; review in 5 days.|अतिरिक्त आहार सलाह; 5 दिन में पुनः देखें।|अतिरिक्त आहार सल्ला; 5 दिवसांत पुन्हा पाहा.')],
                               tests=[t('Stool examination.|मल की जाँच।|शौच तपासणी.')], follow=5))
            else:
                items.append(C(t('Severe persistent diarrhoea|गंभीर लगातार दस्त|तीव्र सततचे जुलाब'), 2, treatment=[refer]))
        if x.bloodInStool:
            if w is None:
                cip = need_weight
            else:
                mg = round(15 * w)
                cip = t(f'Ciprofloxacin about {mg} mg (15 mg/kg) twice daily for 3 days.|सिप्रोफ्लॉक्सासिन लगभग {mg} mg (15 mg/kg) दिन में दो बार, 3 दिन।|सिप्रोफ्लॉक्सासिन सुमारे {mg} mg (15 mg/kg) दिवसातून दोनदा, 3 दिवस.')
            items.append(C(t('Dysentery|पेचिश|आमांश'), 1, treatment=[cip],
                           tests=[t('Stool microscopy if available.|उपलब्ध हो तो मल की माइक्रोस्कोपी।|उपलब्ध असल्यास शौचाची सूक्ष्मदर्शक तपासणी.')], follow=3))

    # Fever
    has_fever = x.fever or (x.tempC is not None and x.tempC >= 37.5)
    if has_fever:
        if x.any_danger or x.stiffNeck:
            items.append(C(t('Very severe febrile disease|अति गंभीर ज्वर रोग|अतिगंभीर ज्वर आजार'), 2, treatment=[refer, para()],
                           tests=[t('Malaria test, blood count and lumbar puncture at the referral facility as indicated.|रेफ़रल केंद्र पर ज़रूरत अनुसार मलेरिया जाँच, रक्त गणना, लम्बर पंक्चर।|संदर्भ केंद्रात गरजेनुसार मलेरिया तपासणी, रक्तगणना, लंबर पंक्चर.')]))
            if x.stiffNeck:
                reasoning.append(t('Stiff neck with fever suggests possible meningitis.|बुखार के साथ गर्दन अकड़न मेनिनजाइटिस का संकेत हो सकता है।|तापासह मान ताठ होणे मेंदूज्वराचे लक्षण असू शकते.'))
        elif x.malariaRisk != 'no' and x.rdt == 'positive':
            if w is None:
                act = need_weight
            elif w < 5:
                act = t('Weight under 5 kg: refer for antimalarial treatment.|वज़न 5 kg से कम: मलेरिया उपचार हेतु रेफ़र करें।|वजन 5 kg पेक्षा कमी: मलेरिया उपचारासाठी पाठवा.')
            else:
                tabs = 1 if w < 15 else (2 if w < 25 else 3)
                act = t(f'Artemether-lumefantrine (20/120 mg): {tabs} tablet(s) twice daily for 3 days, with food.|आर्टेमेथर-ल्यूमेफ़ैन्ट्रिन (20/120 mg): {tabs} गोली दिन में दो बार, 3 दिन, भोजन के साथ।|आर्टेमेथर-ल्युमेफॅन्ट्रिन (20/120 mg): {tabs} गोळी दिवसातून दोनदा, 3 दिवस, अन्नासोबत.')
            items.append(C(t('Malaria (test positive)|मलेरिया (जाँच पॉज़िटिव)|मलेरिया (तपासणी पॉझिटिव्ह)'), 1, treatment=[act, para()], home=[return_now], follow=3))
            reasoning.append(t('Positive malaria rapid test in a malaria-risk area.|मलेरिया जोखिम क्षेत्र में रैपिड टेस्ट पॉज़िटिव।|मलेरिया धोका क्षेत्रात रॅपिड चाचणी पॉझिटिव्ह.'))
        elif x.malariaRisk != 'no' and x.rdt == 'not_done':
            items.append(C(t('Fever - malaria test needed|बुखार - मलेरिया जाँच ज़रूरी|ताप - मलेरिया तपासणी आवश्यक'), 1, treatment=[para()],
                           tests=[t('Malaria rapid diagnostic test (RDT) or blood smear before treatment.|उपचार से पहले मलेरिया रैपिड टेस्ट (RDT) या ब्लड स्मीयर।|उपचारापूर्वी मलेरिया रॅपिड चाचणी (RDT) किंवा रक्त स्मीअर.')], follow=2))
        else:
            items.append(C(t('Fever - no malaria|बुखार - मलेरिया नहीं|ताप - मलेरिया नाही'), 0, treatment=[para()], home=[feed, return_now], follow=2))
            diff.append(t('Look for other causes: viral infection, ear or urinary infection, dengue (in season), typhoid if fever 7 days or more.|अन्य कारण देखें: वायरल, कान या मूत्र संक्रमण, डेंगू (मौसम में), 7+ दिन बुखार हो तो टाइफ़ाइड।|इतर कारणे पाहा: विषाणूजन्य, कान किंवा मूत्र संसर्ग, डेंग्यू (हंगामात), 7+ दिवस ताप असल्यास टायफॉइड.'))
        if x.feverDays >= 7:
            items.append(C(t('Fever for 7 days or more|7 दिन या अधिक बुखार|7 दिवस किंवा अधिक ताप'), 2,
                           treatment=[t('Refer for assessment.|जाँच हेतु रेफ़र करें।|तपासणीसाठी पाठवा.')],
                           tests=[t('Blood count, urine test, typhoid and dengue tests as indicated.|ज़रूरत अनुसार रक्त गणना, मूत्र जाँच, टाइफ़ाइड व डेंगू जाँच।|गरजेनुसार रक्तगणना, लघवी तपासणी, टायफॉइड व डेंग्यू तपासणी.')]))
        if x.measlesRash:
            vit_a = (t('Vitamin A 100,000 IU (6-11 months).|विटामिन A 100,000 IU (6-11 माह)।|जीवनसत्त्व A 100,000 IU (6-11 महिने).') if age < 12
                     else t('Vitamin A 200,000 IU (12 months and over).|विटामिन A 200,000 IU (12 माह व अधिक)।|जीवनसत्त्व A 200,000 IU (12 महिने व अधिक).'))
            items.append(C(t('Possible measles|संभावित खसरा|संभाव्य गोवर'), 1, treatment=[vit_a],
                           tests=[t('Notify the health authority; check eyes and mouth for complications.|स्वास्थ्य विभाग को सूचित करें; आँख-मुँह की जटिलताएँ देखें।|आरोग्य विभागाला कळवा; डोळे-तोंडातील गुंतागुंत पाहा.')], follow=3))

    # Nutrition
    muac = x.muacMm
    if x.oedema or (age >= 6 and muac is not None and muac < 115):
        complicated = x.any_danger or any(c.sev == 2 for c in items)
        if complicated:
            items.append(C(t('Complicated severe acute malnutrition|जटिल गंभीर तीव्र कुपोषण|गुंतागुंतीचे तीव्र कुपोषण'), 2, treatment=[refer]))
        else:
            items.append(C(t('Uncomplicated severe acute malnutrition|अजटिल गंभीर तीव्र कुपोषण|गुंतागुंत नसलेले तीव्र कुपोषण'), 1,
                           treatment=[t('Enrol in an outpatient therapeutic feeding programme (RUTF); give amoxicillin as per protocol.|आउटपेशेंट पोषण कार्यक्रम (RUTF) में भर्ती; प्रोटोकॉल अनुसार अमोक्सिसिलिन।|बाह्यरुग्ण पोषण कार्यक्रमात (RUTF) दाखल करा; प्रोटोकॉलनुसार अमॉक्सिसिलिन.')], follow=7))
        reasoning.append(t('Oedema of both feet indicates severe acute malnutrition.|दोनों पैरों में सूजन गंभीर कुपोषण का संकेत।|दोन्ही पायांना सूज तीव्र कुपोषणाचे लक्षण.') if x.oedema
                         else t('MUAC below 115 mm indicates severe acute malnutrition.|MUAC 115 mm से कम - गंभीर कुपोषण।|MUAC 115 mm पेक्षा कमी - तीव्र कुपोषण.'))
    elif age >= 6 and muac is not None and muac < 125:
        items.append(C(t('Moderate acute malnutrition|मध्यम तीव्र कुपोषण|मध्यम तीव्र कुपोषण'), 1,
                       treatment=[t('Assess feeding and give nutrition counselling; supplementary feeding if available.|आहार का आकलन और पोषण परामर्श; उपलब्ध हो तो पूरक आहार।|आहाराचे मूल्यांकन व पोषण समुपदेशन; उपलब्ध असल्यास पूरक आहार.')], follow=30))
        reasoning.append(t('MUAC 115-124 mm indicates moderate acute malnutrition.|MUAC 115-124 mm - मध्यम कुपोषण।|MUAC 115-124 mm - मध्यम कुपोषण.'))
    elif muac is not None and age >= 6:
        items.append(C(t('No acute malnutrition|कोई तीव्र कुपोषण नहीं|तीव्र कुपोषण नाही'), 0,
                       home=[t('Continue age-appropriate feeding.|आयु अनुसार आहार जारी रखें।|वयानुसार आहार सुरू ठेवा.')]))

    # Growth (weight-for-age screening)
    growth = None
    if w is not None:
        ref = _wfa(age, x.sex)
        if w < ref[0]:
            band = 'severe'
            growth = t(f'Weight {_r(w)} kg is below -3 SD for age (reference median {_r(ref[2])} kg): very low weight-for-age.|वज़न {_r(w)} kg आयु के अनुसार -3 SD से कम (संदर्भ मध्य {_r(ref[2])} kg): बहुत कम वज़न।|वजन {_r(w)} kg वयानुसार -3 SD पेक्षा कमी (संदर्भ मध्य {_r(ref[2])} kg): खूप कमी वजन.')
        elif w < ref[1]:
            band = 'low'
            growth = t(f'Weight {_r(w)} kg is between -3 and -2 SD for age (median {_r(ref[2])} kg): low weight-for-age.|वज़न {_r(w)} kg आयु के अनुसार -3 और -2 SD के बीच (मध्य {_r(ref[2])} kg): कम वज़न।|वजन {_r(w)} kg वयानुसार -3 ते -2 SD दरम्यान (मध्य {_r(ref[2])} kg): कमी वजन.')
        else:
            band = 'normal'
            growth = t(f'Weight {_r(w)} kg is within the expected range for age (median {_r(ref[2])} kg).|वज़न {_r(w)} kg आयु के अनुसार अपेक्षित सीमा में (मध्य {_r(ref[2])} kg)।|वजन {_r(w)} kg वयानुसार अपेक्षित मर्यादेत (मध्य {_r(ref[2])} kg).')
        if band != 'normal' and not any('malnutrition' in c.name.en for c in items):
            items.append(C(t('Low weight for age - feeding assessment needed|आयु के अनुसार कम वज़न - आहार आकलन ज़रूरी|वयानुसार कमी वजन - आहार मूल्यांकन आवश्यक'), 1,
                           treatment=[t('Assess feeding, counsel the caregiver, and check MUAC and oedema.|आहार का आकलन, देखभालकर्ता को परामर्श, MUAC व सूजन जाँचें।|आहार मूल्यांकन, काळजीवाहकाला समुपदेशन, MUAC व सूज तपासा.')], follow=14))
        if x.heightCm is not None and x.heightCm > 30:
            bmi = w / ((x.heightCm / 100) ** 2)
            vitals.append(t(f'BMI {bmi:.1f} kg/m² - interpret with WHO BMI-for-age charts.|BMI {bmi:.1f} kg/m² - WHO BMI-आयु चार्ट से व्याख्या करें।|BMI {bmi:.1f} kg/m² - WHO BMI-वय तक्त्यांनुसार अर्थ लावा.'))

    # Vital sign notes
    if x.tempC is not None:
        tc = f'{x.tempC:.1f}'
        if x.tempC >= 39:
            vitals.append(t(f'High fever ({tc}°C).|तेज़ बुखार ({tc}°C)।|जास्त ताप ({tc}°C).'))
        if x.tempC < 35.5:
            vitals.append(t(f'Low body temperature ({tc}°C) - keep warm and refer.|कम शरीर तापमान ({tc}°C) - गर्म रखें और रेफ़र करें।|कमी शरीर तापमान ({tc}°C) - उबदार ठेवा व पाठवा.'))
    if x.heartRate is not None:
        hi, lo = (160, 100) if age < 12 else (140, 80)
        if x.heartRate > hi:
            vitals.append(t(f'Fast heart rate ({x.heartRate}/min).|तेज़ हृदय गति ({x.heartRate}/मिनट)।|जलद हृदयगती ({x.heartRate}/मिनिट).'))
        if x.heartRate < lo:
            vitals.append(t(f'Slow heart rate ({x.heartRate}/min).|धीमी हृदय गति ({x.heartRate}/मिनट)।|मंद हृदयगती ({x.heartRate}/मिनिट).'))
    if x.spo2 is not None and 90 <= x.spo2 < 94:
        vitals.append(t(f'SpO2 {x.spo2}% is below normal - monitor closely.|SpO2 {x.spo2}% सामान्य से कम - निगरानी रखें।|SpO2 {x.spo2}% सामान्यपेक्षा कमी - लक्ष ठेवा.'))
    if x.spo2 is not None and x.spo2 < 90 and not x.cough:
        items.append(C(t('Low oxygen saturation|कम ऑक्सीजन स्तर|कमी ऑक्सिजन पातळी'), 2, treatment=[refer]))

    if age < 2:
        reasoning.insert(0, t('This child is under 2 months: use the IMCI young infant chart; refer if any danger sign.|बच्चा 2 माह से कम: IMCI शिशु चार्ट का उपयोग करें; कोई खतरे का संकेत हो तो रेफ़र करें।|बाळ 2 महिन्यांपेक्षा लहान: IMCI नवजात तक्ता वापरा; धोक्याचे लक्षण असल्यास पाठवा.'))

    if not items:
        items.append(C(t('No main symptoms recorded|कोई मुख्य लक्षण दर्ज नहीं|मुख्य लक्षणे नोंदवली नाहीत'), 0, home=[feed, return_now]))

    urgency = max(c.sev for c in items)
    emergency = ('General danger sign', 'Severe pneumonia', 'Severe dehydration', 'Very severe febrile', 'Complicated severe')
    if any(c.name.en.startswith(emergency) for c in items):
        urgency = 3

    # Confidence = completeness of the key measurements for the findings present.
    needed, have = 2, int(x.weightKg is not None) + int(x.tempC is not None)
    if x.cough:
        needed += 2
        have += int(x.respRate is not None) + int(x.spo2 is not None)
    if age >= 6:
        needed += 1
        have += int(x.muacMm is not None)
    if has_fever and x.malariaRisk != 'no':
        needed += 1
        have += int(x.rdt != 'not_done')
    confidence = max(0, min(100, round(55 + 45 * have / needed)))

    items.sort(key=lambda c: -c.sev)
    follows = [c.follow for c in items if c.follow is not None]
    follow = min(follows) if follows else None

    # English report sections
    def en(lst):
        return [v.en for v in lst]

    def uniq(seq):
        out = []
        for s in seq:
            if s not in out:
                out.append(s)
        return out

    sev_name = ['Green - home care', 'Yellow - specific treatment', 'Pink - urgent referral']
    measurements = [f'Age: {x.ageMonths} months']
    for label, v, unit in [('Weight', x.weightKg, ' kg'), ('Height/length', x.heightCm, ' cm'), ('Temperature', x.tempC, ' C'),
                           ('Heart rate', x.heartRate, '/min'), ('Respiratory rate', x.respRate, '/min'),
                           ('SpO2', x.spo2, '%'), ('MUAC', x.muacMm, ' mm')]:
        if v is not None:
            measurements.append(f'{label}: {v}{unit}')
    sections = [
        {'title': 'Measurements', 'items': measurements},
        {'title': 'Classifications (IMCI)', 'items': [f'{c.name.en} [{sev_name[c.sev]}]' for c in items]},
        {'title': 'Treatment and doses', 'items': uniq(v for c in items for v in en(c.treatment))},
        {'title': 'Confirmatory tests', 'items': uniq(v for c in items for v in en(c.tests))},
        {'title': 'Home care', 'items': uniq(v for c in items for v in en(c.home))},
        {'title': 'Clinical reasoning', 'items': en(reasoning)},
    ]
    if diff:
        sections.append({'title': 'Differential considerations', 'items': en(diff)})
    if growth or vitals:
        sections.append({'title': 'Growth and vital signs', 'items': ([growth.en] if growth else []) + en(vitals)})
    if follow is not None:
        sections.append({'title': 'Follow-up', 'items': [f'Follow up in {follow} days.']})

    return {
        'items': [c.json() for c in items],
        'urgency': urgency,
        'confidence': confidence,
        'reasoning': [v.json() for v in reasoning],
        'differentials': [v.json() for v in diff],
        'vitalsNotes': [v.json() for v in vitals],
        'growth': growth.json() if growth else None,
        'followUpDays': follow,
        'followReason': ', '.join(c.name.en for c in items if c.follow is not None),
        'report': {
            'title': 'Child assessment (WHO IMCI)',
            'outcome': f"Classifications: {'; '.join(c.name.en for c in items)}. Confidence (data completeness): {confidence}%.",
            'sections': sections,
        },
    }
