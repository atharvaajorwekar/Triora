from .model import *

# Shared wording used by several modules.
_callNow = 'This can be a sign of a life-threatening problem. Seek emergency care now.|यह जानलेवा समस्या का संकेत हो सकता है। तुरंत आपातकालीन इलाज लें।|हे जीवघेण्या समस्येचे लक्षण असू शकते. त्वरित आपत्कालीन उपचार घ्या.'
_dehydR = 'Signs of dehydration need prompt fluids and medical review.|पानी की कमी के लक्षण - तुरंत तरल और डॉक्टर की जाँच ज़रूरी।|निर्जलीकरणाची लक्षणे - त्वरित द्रव आणि डॉक्टरांची तपासणी आवश्यक.'
_paracetamol = 'For fever or pain, paracetamol 500 mg (1 tablet) up to every 6 hours can help; do not exceed 4 tablets (2 g) in 24 hours without medical advice, and avoid it if you have liver disease.|बुखार या दर्द में पैरासिटामोल 500 mg (1 गोली) हर 6 घंटे तक ले सकते हैं; डॉक्टर की सलाह बिना 24 घंटे में 4 गोलियों (2 g) से ज़्यादा न लें, लिवर रोग हो तो न लें।|ताप किंवा वेदनेसाठी पॅरासिटामॉल 500 mg (1 गोळी) दर 6 तासांपर्यंत घेता येते; डॉक्टरांच्या सल्ल्याशिवाय 24 तासांत 4 गोळ्यांपेक्षा (2 g) जास्त घेऊ नका, यकृताचा आजार असल्यास घेऊ नका.'
_ors = 'Sip ORS (oral rehydration solution) frequently - one packet in 1 litre of clean drinking water.|ORS बार-बार घूँट-घूँट पिएँ - एक पैकेट 1 लीटर साफ़ पीने के पानी में।|ORS वारंवार घोट-घोट प्या - एक पाकीट 1 लिटर स्वच्छ पिण्याच्या पाण्यात.'
_noAntibiotics = 'Do not take antibiotics without a prescription.|बिना पर्चे के एंटीबायोटिक न लें।|डॉक्टरांच्या चिठ्ठीशिवाय प्रतिजैविके घेऊ नका.'

ADULT_MODULES = [
  # 1 ---------------------------------------------------------------- FEVER
  Module(
    id= 'fever',
    icon= 'thermostat_outlined',
    name= 'Fever|बुखार|ताप',
    desc= 'High temperature, chills or body ache|तेज़ तापमान, ठंड लगना या बदन दर्द|जास्त तापमान, थंडी किंवा अंगदुखी',
    defaultExpl= 'viral_fever',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Stiff neck or severe headache|गर्दन में अकड़न या तेज़ सिरदर्द|मान ताठ होणे किंवा तीव्र डोकेदुखी', lv= 3, r= _callNow, h= {'meningitis': 5}),
        o('Confusion or very drowsy|भ्रम या बहुत ज़्यादा सुस्ती|गोंधळ किंवा खूप गुंगी', lv= 3, r= _callNow, h= {'meningitis': 3}),
        o('Difficulty breathing|साँस लेने में कठिनाई|श्वास घेण्यास त्रास', lv= 3, r= _callNow, h= {'pneumonia': 3}),
        o('Rash that does not fade when pressed|दबाने पर न मिटने वाले चकत्ते|दाबल्यावर न जाणारे पुरळ', lv= 3, r= _callNow, h= {'meningitis': 3, 'dengue': 2}),
        o('Fits / seizure|दौरा / झटके|झटके / फिट', lv= 3, r= _callNow),
        o('Bleeding gums, nose bleed or black stools|मसूड़ों-नाक से खून या काला मल|हिरड्या-नाकातून रक्त किंवा काळी शौच', lv= 3, r= _callNow, h= {'dengue': 4}),
        noneOpt(),
      ], multi= True, help= 'Warning signs always take priority.|खतरे के संकेत सबसे पहले देखे जाते हैं।|धोक्याची लक्षणे नेहमी प्राधान्याने पाहिली जातात.'),
      onsetQ(),
      durationQ([
        o('Less than 1 day|1 दिन से कम|1 दिवसापेक्षा कमी'),
        o('1 to 3 days|1 से 3 दिन|1 ते 3 दिवस'),
        o('4 to 7 days|4 से 7 दिन|4 ते 7 दिवस', lv= 1, h= {'typhoid': 1},
            r= 'Fever lasting more than 3 days should be checked by a doctor.|3 दिन से ज़्यादा बुखार की डॉक्टर से जाँच कराएँ।|3 दिवसांपेक्षा जास्त तापाची डॉक्टरांकडून तपासणी करा.'),
        o('More than 7 days|7 दिन से ज़्यादा|7 दिवसांपेक्षा जास्त', lv= 2, h= {'typhoid': 3, 'tb': 1},
            r= 'Fever for over a week needs prompt medical evaluation.|एक हफ़्ते से ज़्यादा बुखार की जल्दी जाँच ज़रूरी।|आठवड्यापेक्षा जास्त तापाची लवकर तपासणी आवश्यक.'),
      ]),
      Q('temp', 'Highest temperature measured?|अब तक का सबसे ज़्यादा तापमान?|आतापर्यंतचे सर्वाधिक तापमान?', [
        o('Not measured|नहीं नापा|मोजले नाही'),
        o('Below 38°C (100.4°F)|38°C (100.4°F) से कम|38°C (100.4°F) पेक्षा कमी'),
        o('38 to 39.4°C (100.4 to 103°F)|38 से 39.4°C (100.4 से 103°F)|38 ते 39.4°C (100.4 ते 103°F)'),
        o('39.5°C (103°F) or higher|39.5°C (103°F) या अधिक|39.5°C (103°F) किंवा अधिक', lv= 1,
            r= 'A very high temperature should be checked by a doctor.|बहुत तेज़ बुखार की डॉक्टर से जाँच कराएँ।|खूप जास्त तापाची डॉक्टरांकडून तपासणी करा.'),
      ]),
      Q('assoc', 'Do you also have any of these?|क्या इनमें से कुछ और भी है?|यापैकी आणखी काही आहे का?', [
        o('Cough, cold or sore throat|खाँसी, ज़ुकाम या गले में खराश|खोकला, सर्दी किंवा घसा दुखणे', h= {'viral_fever': 2, 'flu': 2}),
        o('Body aches and chills|बदन दर्द और ठंड लगना|अंगदुखी आणि थंडी', h= {'flu': 2, 'malaria': 1, 'dengue': 1}),
        o('Fever returns with shivering at intervals|कंपकंपी के साथ रुक-रुक कर बुखार|थंडी वाजून ठराविक वेळाने ताप', lv= 1, h= {'malaria': 4},
            r= 'Malaria must be confirmed with a blood test.|मलेरिया की पुष्टि रक्त जाँच से ज़रूरी है।|मलेरियाची खात्री रक्त तपासणीने आवश्यक आहे.'),
        o('Pain behind the eyes or severe joint pain|आँखों के पीछे दर्द या तेज़ जोड़ दर्द|डोळ्यांमागे वेदना किंवा तीव्र सांधेदुखी', lv= 1, h= {'dengue': 4},
            r= 'Dengue needs a blood test and platelet monitoring.|डेंगू के लिए रक्त जाँच और प्लेटलेट निगरानी ज़रूरी।|डेंग्यूसाठी रक्त तपासणी व प्लेटलेट निरीक्षण आवश्यक.'),
        o('Burning or frequent urination|पेशाब में जलन या बार-बार पेशाब|लघवीला जळजळ किंवा वारंवार लघवी', lv= 1, h= {'uti': 5},
            r= 'Urine symptoms with fever may mean a urine infection needing treatment.|बुखार के साथ पेशाब की समस्या संक्रमण हो सकती है।|तापासह लघवीचा त्रास संसर्ग असू शकतो.'),
        o('Loose motions or vomiting|दस्त या उल्टी|जुलाब किंवा उलटी', h= {'typhoid': 1, 'viral_fever': 1}),
        noneOpt(),
      ], multi= True),
      Q('exposure', 'Recent stay in a mosquito-prone or malaria/dengue area?|हाल ही में मच्छर वाले या मलेरिया/डेंगू क्षेत्र में रहे?|अलीकडे डासप्रवण किंवा मलेरिया/डेंग्यू भागात राहिलात का?', [
        o('Yes|हाँ|होय', h= {'malaria': 2, 'dengue': 2}),
        o('No|नहीं|नाही'),
        o('Not sure|पता नहीं|खात्री नाही', h= {'malaria': 1, 'dengue': 1}),
      ]),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Rest and drink plenty of fluids - water, ORS, soups, coconut water.|आराम करें और भरपूर तरल लें - पानी, ORS, सूप, नारियल पानी।|विश्रांती घ्या आणि भरपूर द्रव प्या - पाणी, ORS, सूप, नारळपाणी.',
      _paracetamol,
      'Wear light clothing and sponge with lukewarm (not cold) water.|हल्के कपड़े पहनें, गुनगुने (ठंडे नहीं) पानी से पोंछें।|हलके कपडे घाला, कोमट (थंड नव्हे) पाण्याने अंग पुसा.',
      'Check your temperature morning and evening and note it down.|सुबह-शाम तापमान नापें और लिखें।|सकाळ-संध्याकाळ तापमान मोजा आणि नोंदवा.',
      'Use mosquito nets or repellent to prevent mosquito bites.|मच्छरदानी या रिपेलेंट का प्रयोग करें।|मच्छरदाणी किंवा डास प्रतिबंधक वापरा.',
    ],
    avoid= [
      'Avoid aspirin and ibuprofen until dengue is ruled out - they can increase bleeding.|डेंगू की संभावना खत्म होने तक एस्पिरिन और आइबुप्रोफेन से बचें।|डेंग्यूची शक्यता नाकारेपर्यंत ॲस्पिरिन व आयबुप्रोफेन टाळा.',
      _noAntibiotics,
      'Avoid cold-water baths and heavy blankets.|ठंडे पानी से नहाना और भारी कंबल ओढ़ना न करें।|थंड पाण्याने अंघोळ व जाड पांघरूण टाळा.',
    ],
    warning= [
      'Stiff neck, confusion or severe drowsiness|गर्दन अकड़न, भ्रम या बहुत सुस्ती|मान ताठ, गोंधळ किंवा खूप गुंगी',
      'Difficulty breathing or chest pain|साँस में दिक्कत या छाती दर्द|श्वासास त्रास किंवा छातीत दुखणे',
      'Bleeding from gums or nose, or black stools|मसूड़ों-नाक से खून या काला मल|हिरड्या-नाकातून रक्त किंवा काळी शौच',
      'Unable to keep fluids down or passing very little urine|तरल न रुकना या बहुत कम पेशाब|द्रव न टिकणे किंवा खूप कमी लघवी',
      'Rash that does not fade when pressed|दबाने पर न मिटने वाले चकत्ते|दाबल्यावर न जाणारे पुरळ',
    ],
    consult=
        'See a doctor if fever lasts more than 3 days, keeps returning, is 39.5°C or higher, or if you have a health condition that raises risk.|बुखार 3 दिन से ज़्यादा रहे, बार-बार आए, 39.5°C या अधिक हो, या जोखिम वाली बीमारी हो तो डॉक्टर को दिखाएँ।|ताप 3 दिवसांपेक्षा जास्त राहिल्यास, वारंवार आल्यास, 39.5°C किंवा अधिक असल्यास किंवा धोका वाढवणारा आजार असल्यास डॉक्टरांना दाखवा.',
  ),

  # 2 ------------------------------------------------------------- HEADACHE
  Module(
    id= 'headache',
    icon= 'psychology_outlined',
    name= 'Headache|सिरदर्द|डोकेदुखी',
    desc= 'Pain or pressure in the head|सिर में दर्द या दबाव|डोक्यात वेदना किंवा दाब',
    defaultExpl= 'tension',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Sudden, worst-ever headache (like a thunderclap)|अचानक, जीवन का सबसे तेज़ सिरदर्द|अचानक, आयुष्यातील सर्वात तीव्र डोकेदुखी', lv= 3, r= _callNow, h= {'secondary_head': 5}),
        o('Weakness, numbness, face droop or slurred speech|कमज़ोरी, सुन्नपन, चेहरा टेढ़ा या बोलने में दिक्कत|अशक्तपणा, बधिरपणा, चेहरा वाकडा किंवा अडखळत बोलणे', lv= 3, r= _callNow, h= {'stroke_risk': 6}),
        o('Fever with stiff neck|बुखार के साथ गर्दन अकड़ना|तापासह मान ताठ', lv= 3, r= _callNow, h= {'meningitis': 6}),
        o('Confusion, fainting or loss of vision|भ्रम, बेहोशी या दिखना बंद|गोंधळ, बेशुद्धी किंवा दृष्टी जाणे', lv= 3, r= _callNow, h= {'secondary_head': 4}),
        o('Started after a head injury|सिर की चोट के बाद शुरू हुआ|डोक्याला मार लागल्यानंतर सुरू', lv= 2, h= {'secondary_head': 4},
            r= 'Headache after a head injury needs urgent examination.|सिर की चोट के बाद सिरदर्द की तुरंत जाँच ज़रूरी।|डोक्याला मार लागल्यानंतरच्या डोकेदुखीची तातडीने तपासणी आवश्यक.'),
        noneOpt(),
      ], multi= True),
      onsetQ(),
      durationQ([
        o('A few hours|कुछ घंटे|काही तास'),
        o('1 to 3 days|1 से 3 दिन|1 ते 3 दिवस'),
        o('Comes and goes for weeks or months|हफ़्तों-महीनों से आता-जाता है|आठवडे-महिने येते-जाते', lv= 1, h= {'migraine': 2, 'tension': 1},
            r= 'Recurring headaches are worth discussing with a doctor.|बार-बार होने वाले सिरदर्द के बारे में डॉक्टर से बात करें।|वारंवार होणाऱ्या डोकेदुखीबद्दल डॉक्टरांशी बोला.'),
        o('Getting steadily worse over days or weeks|दिनों-हफ़्तों से लगातार बढ़ रहा है|दिवस-आठवड्यांपासून सतत वाढत आहे', lv= 2, h= {'secondary_head': 3},
            r= 'A headache that keeps getting worse needs prompt evaluation.|लगातार बढ़ते सिरदर्द की जल्दी जाँच ज़रूरी।|सतत वाढणाऱ्या डोकेदुखीची लवकर तपासणी आवश्यक.'),
      ]),
      Q('type', 'What does the pain feel like?|दर्द कैसा महसूस होता है?|वेदना कशी जाणवते?', [
        o('Tight band or pressure around the head|सिर के चारों ओर पट्टी या दबाव|डोक्याभोवती पट्टा किंवा दाब', h= {'tension': 4}),
        o('Throbbing, often on one side|धड़कता हुआ, अक्सर एक तरफ़|ठणकणारी, बहुधा एका बाजूला', h= {'migraine': 4}),
        o('Pressure over forehead, cheeks or around eyes|माथे, गालों या आँखों के आसपास दबाव|कपाळ, गाल किंवा डोळ्यांभोवती दाब', h= {'sinusitis': 4}),
        o('Dull ache all over|पूरे सिर में हल्का दर्द|संपूर्ण डोक्यात मंद वेदना', h= {'dehydration_head': 2, 'tension': 1}),
      ]),
      Q('assoc', 'Any of these along with the headache?|सिरदर्द के साथ इनमें से कुछ?|डोकेदुखीसोबत यापैकी काही?', [
        o('Nausea or vomiting|मतली या उल्टी|मळमळ किंवा उलटी', h= {'migraine': 2}),
        o('Light or sound bothers me|रोशनी या आवाज़ से परेशानी|प्रकाश किंवा आवाज सहन होत नाही', h= {'migraine': 3}),
        o('Blocked nose or cold|बंद नाक या ज़ुकाम|बंद नाक किंवा सर्दी', h= {'sinusitis': 3}),
        o('Long screen time, stress or poor sleep|ज़्यादा स्क्रीन, तनाव या कम नींद|जास्त स्क्रीन, ताण किंवा कमी झोप', h= {'tension': 3}),
        o('Not drinking enough water or skipped meals|कम पानी या भोजन छोड़ा|कमी पाणी किंवा जेवण चुकवले', h= {'dehydration_head': 4}),
        o('Worse in the morning with vomiting|सुबह ज़्यादा, उल्टी के साथ|सकाळी जास्त, उलटीसह', lv= 2, h= {'secondary_head': 3},
            r= 'Morning headaches with vomiting should be checked soon.|सुबह उल्टी के साथ सिरदर्द की जल्दी जाँच कराएँ।|सकाळी उलटीसह डोकेदुखीची लवकर तपासणी करा.'),
        noneOpt(),
      ], multi= True),
      Q('bp', 'Do you have high blood pressure?|क्या आपको हाई ब्लड प्रेशर है?|तुम्हाला उच्च रक्तदाब आहे का?', [
        o('Yes, and my reading today is very high (180/120 or more)|हाँ, आज रीडिंग बहुत ज़्यादा (180/120 या अधिक)|होय, आज वाचन खूप जास्त (180/120 किंवा अधिक)', lv= 2,
            r= 'Very high blood pressure with headache needs urgent care.|बहुत ज़्यादा BP के साथ सिरदर्द में तुरंत इलाज।|खूप जास्त रक्तदाबासह डोकेदुखीसाठी तातडीचे उपचार.'),
        o('Yes, usually controlled|हाँ, आमतौर पर नियंत्रित|होय, सहसा नियंत्रित'),
        o('No / not known|नहीं / पता नहीं|नाही / माहीत नाही'),
      ]),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Rest in a quiet, dim room and drink a glass or two of water.|शांत, कम रोशनी वाले कमरे में आराम करें, 1-2 गिलास पानी पिएँ।|शांत, मंद प्रकाशाच्या खोलीत विश्रांती घ्या, 1-2 ग्लास पाणी प्या.',
      _paracetamol,
      'Take regular breaks from screens and keep a regular sleep routine.|स्क्रीन से नियमित ब्रेक लें और नींद का समय नियमित रखें।|स्क्रीनपासून नियमित विश्रांती घ्या आणि झोपेची वेळ नियमित ठेवा.',
      'Gentle neck and shoulder stretches and a warm compress can ease tension headaches.|गर्दन-कंधे की हल्की स्ट्रेचिंग और गर्म सेंक मदद करते हैं।|मान-खांद्यांचे हलके ताणव्यायाम आणि गरम शेक उपयोगी.',
      'Keep a headache diary to spot triggers such as foods, sleep or stress.|ट्रिगर पहचानने के लिए सिरदर्द डायरी रखें।|कारणे ओळखण्यासाठी डोकेदुखीची नोंदवही ठेवा.',
    ],
    avoid= [
      'Avoid taking painkillers on more than 10 days a month - this can cause rebound headaches.|महीने में 10 दिन से ज़्यादा दर्द निवारक न लें - इससे सिरदर्द बढ़ सकता है।|महिन्यात 10 दिवसांपेक्षा जास्त वेदनाशामक घेऊ नका - डोकेदुखी वाढू शकते.',
      'Avoid skipping meals, too much caffeine and alcohol.|भोजन छोड़ना, ज़्यादा कैफ़ीन और शराब से बचें।|जेवण चुकवणे, जास्त कॅफिन आणि मद्य टाळा.',
    ],
    warning= [
      'Sudden, severe "worst ever" headache|अचानक, अब तक का सबसे तेज़ सिरदर्द|अचानक, आतापर्यंतची सर्वात तीव्र डोकेदुखी',
      'Weakness, numbness, face droop or speech difficulty|कमज़ोरी, सुन्नपन, चेहरा टेढ़ा या बोलने में दिक्कत|अशक्तपणा, बधिरपणा, चेहरा वाकडा किंवा बोलण्यास त्रास',
      'Fever with stiff neck or a rash|बुखार के साथ गर्दन अकड़ना या चकत्ते|तापासह मान ताठ किंवा पुरळ',
      'Headache after a head injury|सिर की चोट के बाद सिरदर्द|डोक्याला मार लागल्यानंतर डोकेदुखी',
      'Headache that keeps getting worse|लगातार बढ़ता सिरदर्द|सतत वाढणारी डोकेदुखी',
    ],
    consult=
        'See a doctor if headaches are frequent, wake you from sleep, change in pattern, or need painkillers often.|सिरदर्द बार-बार हो, नींद से जगाए, स्वरूप बदले या अक्सर दवा लेनी पड़े तो डॉक्टर को दिखाएँ।|डोकेदुखी वारंवार होत असल्यास, झोपेतून उठवत असल्यास, स्वरूप बदलल्यास किंवा वारंवार औषध लागल्यास डॉक्टरांना दाखवा.',
  ),

  # 3 ---------------------------------------------------------- COLD & COUGH
  Module(
    id= 'cough',
    icon= 'air_outlined',
    name= 'Cold and cough|सर्दी और खाँसी|सर्दी आणि खोकला',
    desc= 'Runny nose, sneezing or cough|बहती नाक, छींक या खाँसी|वाहणारे नाक, शिंका किंवा खोकला',
    defaultExpl= 'common_cold',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Breathless at rest or unable to speak full sentences|आराम में भी साँस फूलना या पूरा वाक्य न बोल पाना|विश्रांतीतही धाप किंवा पूर्ण वाक्य बोलता न येणे', lv= 3, r= _callNow, h= {'pneumonia': 4}),
        o('Bluish lips or face|होंठ या चेहरा नीला|ओठ किंवा चेहरा निळसर', lv= 3, r= _callNow, h= {'pneumonia': 3}),
        o('Chest pain with breathing difficulty|साँस की दिक्कत के साथ छाती दर्द|श्वासाच्या त्रासासह छातीत दुखणे', lv= 3, r= _callNow, h= {'pneumonia': 3}),
        o('Coughing up blood|खाँसी में खून|खोकल्यातून रक्त', lv= 2, h= {'tb': 3},
            r= 'Coughing up blood needs urgent evaluation.|खाँसी में खून आने की तुरंत जाँच ज़रूरी।|खोकल्यातून रक्त आल्यास तातडीने तपासणी आवश्यक.'),
        noneOpt(),
      ], multi= True),
      durationQ([
        o('Less than 1 week|1 हफ़्ते से कम|1 आठवड्यापेक्षा कमी', h= {'common_cold': 2}),
        o('1 to 3 weeks|1 से 3 हफ़्ते|1 ते 3 आठवडे', h= {'bronchitis': 2}),
        o('More than 3 weeks|3 हफ़्ते से ज़्यादा|3 आठवड्यांपेक्षा जास्त', lv= 1, h= {'tb': 3, 'asthma_allergy': 1},
            r= 'A cough lasting over 3 weeks should be checked, including for TB.|3 हफ़्ते से ज़्यादा खाँसी की जाँच ज़रूरी, टीबी सहित।|3 आठवड्यांपेक्षा जास्त खोकल्याची तपासणी आवश्यक, टीबीसह.'),
      ]),
      Q('type', 'What kind of cough?|खाँसी कैसी है?|खोकला कसा आहे?', [
        o('Mostly runny nose and sneezing, little cough|ज़्यादातर बहती नाक और छींक, कम खाँसी|मुख्यतः वाहणारे नाक व शिंका, थोडा खोकला', h= {'common_cold': 4}),
        o('Dry cough|सूखी खाँसी|कोरडा खोकला', h= {'common_cold': 1, 'asthma_allergy': 2}),
        o('Cough with yellow or green phlegm|पीले या हरे बलगम वाली खाँसी|पिवळा किंवा हिरवा कफ असलेला खोकला', h= {'bronchitis': 3, 'pneumonia': 1}),
      ]),
      Q('assoc', 'Any of these?|इनमें से कुछ?|यापैकी काही?', [
        o('Fever of 38°C or more|38°C या अधिक बुखार|38°C किंवा अधिक ताप', h= {'flu': 2, 'pneumonia': 2}),
        o('Wheezing or whistling breath|सीटी जैसी साँस|शिट्टीसारखा श्वास', lv= 1, h= {'asthma_allergy': 4},
            r= 'Wheezing should be assessed by a doctor.|सीटी जैसी साँस की डॉक्टर से जाँच कराएँ।|शिट्टीसारख्या श्वासाची डॉक्टरांकडून तपासणी करा.'),
        o('Breathless on walking or climbing stairs|चलने या सीढ़ी चढ़ने पर साँस फूलना|चालताना किंवा जिना चढताना धाप', lv= 2, h= {'pneumonia': 3},
            r= 'Breathlessness with cough needs prompt examination.|खाँसी के साथ साँस फूलने की जल्दी जाँच ज़रूरी।|खोकल्यासह धाप लागल्यास लवकर तपासणी आवश्यक.'),
        o('Weight loss or night sweats|वज़न घटना या रात में पसीना|वजन घटणे किंवा रात्री घाम', lv= 1, h= {'tb': 4},
            r= 'Weight loss or night sweats with cough should be tested for TB.|खाँसी के साथ वज़न घटे या रात में पसीना आए तो टीबी जाँच।|खोकल्यासह वजन घटल्यास किंवा रात्री घाम आल्यास टीबी तपासणी.'),
        o('Worse with dust, smoke or cold air|धूल, धुआँ या ठंडी हवा से बढ़ती है|धूळ, धूर किंवा थंड हवेने वाढतो', h= {'asthma_allergy': 3}),
        o('Body aches and tiredness|बदन दर्द और थकान|अंगदुखी आणि थकवा', h= {'flu': 3}),
        noneOpt(),
      ], multi= True),
      Q('smoke', 'Do you smoke?|क्या आप धूम्रपान करते हैं?|तुम्ही धूम्रपान करता का?', [
        o('Yes|हाँ|होय', h= {'bronchitis': 1}),
        o('No|नहीं|नाही'),
      ]),
      severityQ(severeLevel= 2),
      riskQ(),
    ],
    selfCare= [
      'Rest, drink warm fluids and keep well hydrated.|आराम करें, गर्म तरल पिएँ, पानी भरपूर लें।|विश्रांती घ्या, गरम द्रव प्या, भरपूर पाणी घ्या.',
      'Steam inhalation and warm salt-water gargles can ease congestion and throat irritation.|भाप लेना और गुनगुने नमक पानी से गरारे मदद करते हैं।|वाफ घेणे आणि कोमट मिठाच्या पाण्याने गुळण्या उपयोगी.',
      'A spoon of honey in warm water can soothe cough (not for children under 1 year).|गुनगुने पानी में एक चम्मच शहद खाँसी में आराम देता है (1 साल से छोटे बच्चों को नहीं)।|कोमट पाण्यात एक चमचा मध खोकल्यास आराम देतो (1 वर्षाखालील मुलांना नाही).',
      _paracetamol,
      'Cover coughs and sneezes and wash hands often to protect others.|खाँसते-छींकते समय मुँह ढकें, हाथ धोते रहें।|खोकताना-शिंकताना तोंड झाका, हात वारंवार धुवा.',
    ],
    avoid= [
      _noAntibiotics,
      'Avoid smoking and smoky or dusty places.|धूम्रपान और धुएँ-धूल वाली जगहों से बचें।|धूम्रपान आणि धूर-धुळीची ठिकाणे टाळा.',
      'Avoid cough syrups with codeine unless prescribed.|बिना पर्चे कोडीन वाले कफ सिरप न लें।|डॉक्टरांच्या सल्ल्याशिवाय कोडीनयुक्त कफ सिरप घेऊ नका.',
    ],
    warning= [
      'Breathlessness at rest or bluish lips|आराम में साँस फूलना या नीले होंठ|विश्रांतीत धाप किंवा निळसर ओठ',
      'Chest pain when breathing|साँस लेते समय छाती में दर्द|श्वास घेताना छातीत दुखणे',
      'Coughing up blood|खाँसी में खून|खोकल्यातून रक्त',
      'High fever that is not settling after 3 days|3 दिन बाद भी न उतरने वाला तेज़ बुखार|3 दिवसांनंतरही न उतरणारा जास्त ताप',
    ],
    consult=
        'See a doctor if cough lasts over 3 weeks, you have wheeze or breathlessness, weight loss, or fever beyond 3 days.|खाँसी 3 हफ़्ते से ज़्यादा, सीटी या साँस फूलना, वज़न घटना या 3 दिन से ज़्यादा बुखार हो तो डॉक्टर को दिखाएँ।|खोकला 3 आठवड्यांपेक्षा जास्त, शिट्टी किंवा धाप, वजन घटणे किंवा 3 दिवसांपेक्षा जास्त ताप असल्यास डॉक्टरांना दाखवा.',
  ),

  # 4 ----------------------------------------------------------- SORE THROAT
  Module(
    id= 'throat',
    icon= 'record_voice_over_outlined',
    name= 'Sore throat|गले में खराश|घसा दुखणे',
    desc= 'Pain or scratchiness when swallowing|निगलते समय दर्द या खराश|गिळताना वेदना किंवा खवखव',
    defaultExpl= 'viral_throat',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Difficulty breathing or noisy breathing|साँस लेने में दिक्कत या आवाज़ के साथ साँस|श्वासास त्रास किंवा आवाज करत श्वास', lv= 3, r= _callNow, h= {'abscess': 3}),
        o('Cannot swallow saliva or drooling|लार भी न निगल पाना या लार टपकना|लाळ गिळता न येणे किंवा लाळ गळणे', lv= 3, r= _callNow, h= {'abscess': 4}),
        o('Cannot open the mouth fully, severe one-sided pain|मुँह पूरा न खुलना, एक तरफ़ तेज़ दर्द|तोंड पूर्ण न उघडणे, एका बाजूला तीव्र वेदना', lv= 2, h= {'abscess': 5},
            r= 'This pattern can mean a throat abscess that needs urgent care.|यह गले में फोड़े का संकेत हो सकता है, तुरंत इलाज ज़रूरी।|हे घशातील गळूचे लक्षण असू शकते, तातडीचे उपचार आवश्यक.'),
        noneOpt(),
      ], multi= True),
      durationQ([
        o('1 to 3 days|1 से 3 दिन|1 ते 3 दिवस'),
        o('4 to 7 days|4 से 7 दिन|4 ते 7 दिवस'),
        o('More than 7 days|7 दिन से ज़्यादा|7 दिवसांपेक्षा जास्त', lv= 1,
            r= 'A sore throat lasting more than a week should be examined.|एक हफ़्ते से ज़्यादा खराश की जाँच कराएँ।|आठवड्यापेक्षा जास्त घसा दुखत असल्यास तपासणी करा.'),
      ]),
      Q('signs', 'Which of these do you have?|इनमें से क्या-क्या है?|यापैकी काय काय आहे?', [
        o('Fever of 38°C or more|38°C या अधिक बुखार|38°C किंवा अधिक ताप', h= {'strep': 2}),
        o('White patches or pus on tonsils|टॉन्सिल पर सफेद धब्बे या मवाद|टॉन्सिलवर पांढरे डाग किंवा पू', lv= 1, h= {'strep': 3},
            r= 'White patches with fever may need a doctor to decide on antibiotics.|बुखार के साथ सफेद धब्बे - डॉक्टर एंटीबायोटिक तय करेंगे।|तापासह पांढरे डाग - डॉक्टर प्रतिजैविक ठरवतील.'),
        o('Swollen, tender glands in the neck|गर्दन में सूजी, दर्द वाली गाँठें|मानेत सुजलेल्या, दुखणाऱ्या गाठी', h= {'strep': 2}),
        o('Cough, runny nose or hoarse voice|खाँसी, बहती नाक या भारी आवाज़|खोकला, वाहणारे नाक किंवा घोगरा आवाज', h= {'viral_throat': 4}),
        noneOpt(),
      ], multi= True),
      Q('voice', 'Has your voice been hoarse for more than 3 weeks?|क्या 3 हफ़्ते से ज़्यादा से आवाज़ भारी है?|3 आठवड्यांपेक्षा जास्त काळ आवाज घोगरा आहे का?', [
        o('Yes|हाँ|होय', lv= 1,
            r= 'Hoarseness for over 3 weeks should be checked by a doctor.|3 हफ़्ते से ज़्यादा भारी आवाज़ की डॉक्टर से जाँच।|3 आठवड्यांपेक्षा जास्त घोगऱ्या आवाजाची डॉक्टरांकडून तपासणी.'),
        o('No|नहीं|नाही'),
      ]),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Gargle with warm salt water (half a teaspoon of salt in a glass of water) 3-4 times a day.|गुनगुने नमक पानी से दिन में 3-4 बार गरारे करें (एक गिलास में आधा चम्मच नमक)।|कोमट मिठाच्या पाण्याने दिवसातून 3-4 वेळा गुळण्या करा (एका ग्लासात अर्धा चमचा मीठ).',
      'Drink warm fluids such as tea with honey, soups or warm water.|शहद वाली चाय, सूप या गुनगुना पानी पिएँ।|मध घातलेला चहा, सूप किंवा कोमट पाणी प्या.',
      _paracetamol,
      'Rest your voice and keep the room air moist.|आवाज़ को आराम दें, कमरे की हवा में नमी रखें।|आवाजाला विश्रांती द्या, खोलीत आर्द्रता ठेवा.',
    ],
    avoid= [
      _noAntibiotics,
      'Avoid smoking, very cold drinks and shouting.|धूम्रपान, बहुत ठंडे पेय और चिल्लाने से बचें।|धूम्रपान, खूप थंड पेये आणि ओरडणे टाळा.',
    ],
    warning= [
      'Difficulty breathing or swallowing saliva|साँस लेने या लार निगलने में दिक्कत|श्वास घेण्यास किंवा लाळ गिळण्यास त्रास',
      'Unable to open the mouth or severe one-sided swelling|मुँह न खुलना या एक तरफ़ तेज़ सूजन|तोंड न उघडणे किंवा एका बाजूला तीव्र सूज',
      'High fever with a rash|चकत्ते के साथ तेज़ बुखार|पुरळासह जास्त ताप',
    ],
    consult=
        'See a doctor if it lasts more than a week, you have high fever with white patches, or swallowing is very painful.|एक हफ़्ते से ज़्यादा रहे, तेज़ बुखार व सफेद धब्बे हों या निगलना बहुत दर्दनाक हो तो डॉक्टर को दिखाएँ।|आठवड्यापेक्षा जास्त राहिल्यास, जास्त ताप व पांढरे डाग असल्यास किंवा गिळणे खूप वेदनादायक असल्यास डॉक्टरांना दाखवा.',
  ),

  # 5 ------------------------------------------------------------ DIARRHOEA
  Module(
    id= 'diarrhoea',
    icon= 'water_drop_outlined',
    name= 'Diarrhoea|दस्त|जुलाब (अतिसार)',
    desc= 'Loose or watery stools|पतले या पानी जैसे दस्त|पातळ किंवा पाण्यासारखी शौच',
    defaultExpl= 'gastro',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Confused, very drowsy or fainting|भ्रम, बहुत सुस्ती या बेहोशी|गोंधळ, खूप गुंगी किंवा बेशुद्धी', lv= 3, r= _callNow, h= {'severe_dehyd': 5}),
        o('No urine for 8 hours or more|8 घंटे या अधिक से पेशाब नहीं|8 तास किंवा अधिक लघवी नाही', lv= 3, r= _dehydR, h= {'severe_dehyd': 4}),
        o('Black, tarry stools|काला, तारकोल जैसा मल|काळी, डांबरासारखी शौच', lv= 3, r= _callNow, h= {'ulcer': 3}),
        o('Severe belly pain that does not ease|लगातार तेज़ पेट दर्द|सतत तीव्र पोटदुखी', lv= 2,
            r= 'Severe abdominal pain needs urgent examination.|तेज़ पेट दर्द की तुरंत जाँच ज़रूरी।|तीव्र पोटदुखीची तातडीने तपासणी आवश्यक.'),
        noneOpt(),
      ], multi= True),
      durationQ([
        o('Less than 1 day|1 दिन से कम|1 दिवसापेक्षा कमी', h= {'food_poison': 2}),
        o('1 to 3 days|1 से 3 दिन|1 ते 3 दिवस', h= {'gastro': 2}),
        o('4 to 13 days|4 से 13 दिन|4 ते 13 दिवस', lv= 1,
            r= 'Diarrhoea for more than 3 days should be checked by a doctor.|3 दिन से ज़्यादा दस्त की डॉक्टर से जाँच कराएँ।|3 दिवसांपेक्षा जास्त जुलाबाची डॉक्टरांकडून तपासणी करा.'),
        o('14 days or more|14 दिन या अधिक|14 दिवस किंवा अधिक', lv= 1, h= {'ibs': 2},
            r= 'Diarrhoea for 2 weeks or more is persistent and needs evaluation.|2 हफ़्ते या अधिक दस्त - जाँच ज़रूरी।|2 आठवडे किंवा अधिक जुलाब - तपासणी आवश्यक.'),
      ]),
      Q('freq', 'How many loose stools in the last 24 hours?|पिछले 24 घंटे में कितनी बार पतले दस्त?|मागील 24 तासांत किती वेळा पातळ शौच?', [
        o('1 to 3|1 से 3|1 ते 3'),
        o('4 to 6|4 से 6|4 ते 6'),
        o('More than 6, or large watery amounts|6 से ज़्यादा, या बहुत पानी जैसे|6 पेक्षा जास्त, किंवा खूप पाण्यासारखे', lv= 2, h= {'cholera_like': 4},
            r= 'Frequent watery stools can dehydrate quickly - start ORS and get checked today.|बार-बार पानी जैसे दस्त से जल्दी पानी की कमी होती है - ORS शुरू करें, आज ही जाँच कराएँ।|वारंवार पाण्यासारख्या जुलाबाने लवकर निर्जलीकरण होते - ORS सुरू करा, आजच तपासणी करा.'),
      ]),
      Q('stool', 'Is there blood or mucus in the stool?|क्या मल में खून या आँव है?|शौचात रक्त किंवा आव आहे का?', [
        o('Blood|खून|रक्त', lv= 2, h= {'dysentery': 5},
            r= 'Blood in stool needs medical treatment.|मल में खून - डॉक्टरी इलाज ज़रूरी।|शौचात रक्त - वैद्यकीय उपचार आवश्यक.'),
        o('Mucus only|सिर्फ़ आँव|फक्त आव', h= {'dysentery': 1, 'ibs': 1}),
        o('Neither|दोनों नहीं|दोन्ही नाही'),
      ]),
      Q('dehyd', 'Any signs of dehydration?|पानी की कमी के कोई संकेत?|निर्जलीकरणाची काही लक्षणे?', [
        o('Very thirsty, dry mouth|बहुत प्यास, मुँह सूखना|खूप तहान, तोंड कोरडे', h= {'moderate_dehyd': 2}),
        o('Passing little, dark urine|कम और गहरे रंग का पेशाब|कमी आणि गडद लघवी', lv= 2, r= _dehydR, h= {'moderate_dehyd': 3}),
        o('Dizzy when standing up|खड़े होने पर चक्कर|उभे राहताना चक्कर', lv= 2, r= _dehydR, h= {'moderate_dehyd': 3}),
        o('Cannot keep fluids down|तरल पदार्थ नहीं रुकते|द्रव पदार्थ टिकत नाहीत', lv= 2, r= _dehydR, h= {'severe_dehyd': 2}),
        noneOpt(),
      ], multi= True),
      Q('cause', 'Anything that might explain it?|क्या कोई कारण हो सकता है?|याचे काही कारण असू शकते का?', [
        o('Ate outside or others who ate the same food are ill|बाहर खाया या साथ खाने वाले भी बीमार|बाहेर खाल्ले किंवा सोबत जेवलेलेही आजारी', h= {'food_poison': 4}),
        o('Fever and vomiting as well|बुखार और उल्टी भी|ताप आणि उलटीही', h= {'gastro': 3}),
        o('Started a new medicine (e.g. antibiotic)|नई दवा शुरू की (जैसे एंटीबायोटिक)|नवीन औषध सुरू केले (उदा. प्रतिजैविक)', lv= 1,
            r= 'Tell your doctor if diarrhoea started after a new medicine.|नई दवा के बाद दस्त हों तो डॉक्टर को बताएँ।|नवीन औषधानंतर जुलाब सुरू झाल्यास डॉक्टरांना सांगा.'),
        o('Not sure|पता नहीं|खात्री नाही'),
      ]),
      riskQ(),
    ],
    selfCare= [
      _ors,
      'Drink an extra glass of fluid after every loose stool.|हर पतले दस्त के बाद एक गिलास अतिरिक्त तरल पिएँ।|प्रत्येक पातळ शौचानंतर एक ग्लास जास्त द्रव प्या.',
      'Keep eating light food - rice, khichdi, curd, banana, dal water.|हल्का खाना खाते रहें - चावल, खिचड़ी, दही, केला, दाल का पानी।|हलके अन्न खात राहा - भात, खिचडी, दही, केळे, वरणाचे पाणी.',
      'Wash hands with soap after using the toilet and before eating.|शौच के बाद और खाने से पहले साबुन से हाथ धोएँ।|शौचानंतर आणि जेवणापूर्वी साबणाने हात धुवा.',
      'Drink boiled or filtered water.|उबला या फ़िल्टर किया पानी पिएँ।|उकळलेले किंवा गाळलेले पाणी प्या.',
    ],
    avoid= [
      'Avoid anti-diarrhoea tablets (like loperamide) if there is blood in stool or fever.|मल में खून या बुखार हो तो दस्त रोकने की गोली (जैसे लोपेरामाइड) न लें।|शौचात रक्त किंवा ताप असल्यास जुलाब थांबवणाऱ्या गोळ्या (उदा. लोपेरामाइड) घेऊ नका.',
      'Avoid sugary soft drinks, alcohol, oily and spicy food.|मीठे शीतल पेय, शराब, तला-मसालेदार भोजन न लें।|गोड शीतपेये, मद्य, तेलकट-तिखट अन्न टाळा.',
      _noAntibiotics,
    ],
    warning= [
      'Blood in stool or black stools|मल में खून या काला मल|शौचात रक्त किंवा काळी शौच',
      'Little or no urine, dizziness, very dry mouth|बहुत कम या पेशाब न होना, चक्कर, मुँह बहुत सूखा|कमी किंवा लघवी नसणे, चक्कर, तोंड खूप कोरडे',
      'Unable to drink or keep fluids down|पी न पाना या तरल न रुकना|पिता न येणे किंवा द्रव न टिकणे',
      'High fever or severe belly pain|तेज़ बुखार या तेज़ पेट दर्द|जास्त ताप किंवा तीव्र पोटदुखी',
    ],
    consult=
        'See a doctor if diarrhoea lasts more than 3 days, has blood, or you show signs of dehydration.|दस्त 3 दिन से ज़्यादा रहें, खून हो या पानी की कमी के संकेत हों तो डॉक्टर को दिखाएँ।|जुलाब 3 दिवसांपेक्षा जास्त राहिल्यास, रक्त असल्यास किंवा निर्जलीकरणाची लक्षणे असल्यास डॉक्टरांना दाखवा.',
  ),

  # 6 ------------------------------------------------------------- VOMITING
  Module(
    id= 'vomiting',
    icon= 'sick_outlined',
    name= 'Vomiting|उल्टी|उलटी',
    desc= 'Nausea or throwing up|मतली या उल्टी होना|मळमळ किंवा उलटी होणे',
    defaultExpl= 'gastro',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Vomiting blood or coffee-ground material|खून या कॉफ़ी जैसे कणों की उल्टी|रक्ताची किंवा कॉफीसारख्या कणांची उलटी', lv= 3, r= _callNow, h= {'ulcer': 4}),
        o('Severe headache, stiff neck or confusion|तेज़ सिरदर्द, गर्दन अकड़ना या भ्रम|तीव्र डोकेदुखी, मान ताठ किंवा गोंधळ', lv= 3, r= _callNow, h= {'meningitis': 4}),
        o('After a head injury|सिर की चोट के बाद|डोक्याला मार लागल्यानंतर', lv= 3, r= _callNow, h= {'secondary_head': 3}),
        o('Chest pain or severe belly pain|छाती दर्द या तेज़ पेट दर्द|छातीत दुखणे किंवा तीव्र पोटदुखी', lv= 3, r= _callNow, h= {'heart_risk': 2, 'obstruction': 2}),
        o('Green (bile) vomit with swollen belly|हरी (पित्त) उल्टी और फूला पेट|हिरवी (पित्त) उलटी आणि फुगलेले पोट', lv= 2, h= {'obstruction': 5},
            r= 'Green vomit with a swollen belly can mean a blockage.|हरी उल्टी और फूला पेट रुकावट का संकेत हो सकता है।|हिरवी उलटी व फुगलेले पोट अडथळ्याचे लक्षण असू शकते.'),
        noneOpt(),
      ], multi= True),
      durationQ([
        o('Less than 1 day|1 दिन से कम|1 दिवसापेक्षा कमी', h= {'food_poison': 2}),
        o('1 to 2 days|1 से 2 दिन|1 ते 2 दिवस', h= {'gastro': 2}),
        o('More than 2 days|2 दिन से ज़्यादा|2 दिवसांपेक्षा जास्त', lv= 1,
            r= 'Vomiting for more than 2 days should be checked.|2 दिन से ज़्यादा उल्टी की जाँच कराएँ।|2 दिवसांपेक्षा जास्त उलटीची तपासणी करा.'),
      ]),
      Q('fluids', 'Can you keep fluids down?|क्या पानी/तरल पेट में रुकता है?|पाणी/द्रव पोटात टिकते का?', [
        o('Yes, small sips stay down|हाँ, छोटे घूँट रुक जाते हैं|होय, लहान घोट टिकतात'),
        o('No, everything comes back for over 12 hours|नहीं, 12 घंटे से ज़्यादा से सब बाहर आता है|नाही, 12 तासांपेक्षा जास्त सर्व बाहेर येते', lv= 2, h= {'moderate_dehyd': 3},
            r= 'Not keeping fluids down risks dehydration - you may need treatment today.|तरल न रुकने से पानी की कमी का खतरा - आज इलाज ज़रूरी हो सकता है।|द्रव न टिकल्याने निर्जलीकरणाचा धोका - आज उपचार लागू शकतात.'),
      ]),
      Q('assoc', 'Any of these as well?|इनमें से कुछ और?|यापैकी आणखी काही?', [
        o('Loose motions|दस्त|जुलाब', h= {'gastro': 4}),
        o('Others who ate the same food are ill|साथ खाने वाले भी बीमार|सोबत जेवलेलेही आजारी', h= {'food_poison': 4}),
        o('Burning in the upper stomach|ऊपरी पेट में जलन|वरच्या पोटात जळजळ', h= {'gastritis': 3}),
        o('Headache with light sensitivity|रोशनी से परेशानी वाला सिरदर्द|प्रकाश सहन न होणारी डोकेदुखी', h= {'migraine': 3}),
        o('Pregnant or could be pregnant|गर्भवती या गर्भ की संभावना|गर्भवती किंवा गर्भाची शक्यता', lv= 1,
            r= 'Vomiting in pregnancy should be discussed with your doctor.|गर्भावस्था में उल्टी के बारे में डॉक्टर से बात करें।|गर्भावस्थेतील उलटीबद्दल डॉक्टरांशी बोला.'),
        noneOpt(),
      ], multi= True),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Rest the stomach for an hour, then take small sips of ORS or water every few minutes.|पेट को एक घंटा आराम दें, फिर हर कुछ मिनट में ORS या पानी के छोटे घूँट लें।|पोटाला एक तास विश्रांती द्या, मग दर काही मिनिटांनी ORS किंवा पाण्याचे लहान घोट घ्या.',
      'Gradually start bland foods - toast, rice, banana, khichdi.|धीरे-धीरे हल्का भोजन शुरू करें - टोस्ट, चावल, केला, खिचड़ी।|हळूहळू हलके अन्न सुरू करा - टोस्ट, भात, केळे, खिचडी.',
      'Sip ginger or lemon water if it helps nausea.|मतली में अदरक या नींबू पानी के घूँट मदद कर सकते हैं।|मळमळीसाठी आले किंवा लिंबूपाण्याचे घोट उपयोगी.',
    ],
    avoid= [
      'Avoid large meals, oily food and milk until vomiting settles.|उल्टी रुकने तक भारी भोजन, तला खाना और दूध न लें।|उलटी थांबेपर्यंत जड जेवण, तेलकट अन्न आणि दूध टाळा.',
      'Do not take anti-vomiting medicines without advice if you are pregnant.|गर्भवती हैं तो बिना सलाह उल्टी रोकने की दवा न लें।|गर्भवती असल्यास सल्ल्याशिवाय उलटीविरोधी औषध घेऊ नका.',
    ],
    warning= [
      'Blood or coffee-ground material in vomit|उल्टी में खून या कॉफ़ी जैसे कण|उलटीत रक्त किंवा कॉफीसारखे कण',
      'Unable to keep any fluids down for 12 hours|12 घंटे तक कोई तरल न रुकना|12 तास कोणतेही द्रव न टिकणे',
      'Severe headache, stiff neck, or confusion|तेज़ सिरदर्द, गर्दन अकड़ना या भ्रम|तीव्र डोकेदुखी, मान ताठ किंवा गोंधळ',
      'Severe belly pain or a swollen, hard belly|तेज़ पेट दर्द या फूला, सख़्त पेट|तीव्र पोटदुखी किंवा फुगलेले, कडक पोट',
    ],
    consult=
        'See a doctor if vomiting lasts over 2 days, you cannot keep fluids down, or you are pregnant or diabetic.|उल्टी 2 दिन से ज़्यादा, तरल न रुके, या आप गर्भवती/डायबिटिक हों तो डॉक्टर को दिखाएँ।|उलटी 2 दिवसांपेक्षा जास्त, द्रव न टिकल्यास किंवा तुम्ही गर्भवती/मधुमेही असल्यास डॉक्टरांना दाखवा.',
  ),

  # 7 ---------------------------------------------------------- STOMACH PAIN
  Module(
    id= 'stomach',
    icon= 'accessibility_new_outlined',
    name= 'Stomach pain|पेट दर्द|पोटदुखी',
    desc= 'Pain or cramps in the belly|पेट में दर्द या मरोड़|पोटात वेदना किंवा मुरडा',
    defaultExpl= 'dyspepsia',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Pain spreading to chest, arm, jaw or back with sweating|पसीने के साथ दर्द छाती, बाँह, जबड़े या पीठ तक|घामासह वेदना छाती, हात, जबडा किंवा पाठीपर्यंत', lv= 3, r= _callNow, h= {'heart_risk': 6}),
        o('Belly is hard and very painful to touch or move|पेट सख़्त और छूने/हिलने पर बहुत दर्द|पोट कडक आणि स्पर्श/हालचालीने खूप दुखते', lv= 3, r= _callNow, h= {'appendicitis': 2, 'obstruction': 2}),
        o('Vomiting blood or black stools|खून की उल्टी या काला मल|रक्ताची उलटी किंवा काळी शौच', lv= 3, r= _callNow, h= {'ulcer': 5}),
        o('Pregnant with pain or bleeding|गर्भावस्था में दर्द या रक्तस्राव|गर्भावस्थेत वेदना किंवा रक्तस्राव', lv= 3, r= _callNow),
        o('Swollen belly, no gas passed, repeated vomiting|फूला पेट, गैस नहीं, बार-बार उल्टी|फुगलेले पोट, वायू नाही, वारंवार उलटी', lv= 3, r= _callNow, h= {'obstruction': 6}),
        noneOpt(),
      ], multi= True),
      Q('where', 'Where is the pain mainly?|दर्द मुख्य रूप से कहाँ है?|वेदना मुख्यतः कुठे आहे?', [
        o('Upper middle (below the chest)|ऊपर बीच में (छाती के नीचे)|वर मध्यभागी (छातीखाली)', h= {'gastritis': 3, 'ulcer': 1, 'dyspepsia': 2}),
        o('Upper right|ऊपर दाहिनी ओर|वर उजवीकडे', h= {'gallstones': 4}),
        o('Lower right|नीचे दाहिनी ओर|खाली उजवीकडे', lv= 1, h= {'appendicitis': 4},
            r= 'Lower right pain should be examined to rule out appendicitis.|दाहिने निचले दर्द की अपेंडिसाइटिस के लिए जाँच ज़रूरी।|उजव्या खालच्या वेदनेची अपेंडिसायटिससाठी तपासणी आवश्यक.'),
        o('Lower belly, with burning urine|निचला पेट, पेशाब में जलन के साथ|खालचे पोट, लघवीच्या जळजळीसह', lv= 1, h= {'uti': 5},
            r= 'A urine test can confirm a urinary infection.|पेशाब की जाँच से संक्रमण की पुष्टि होगी।|लघवी तपासणीने संसर्गाची खात्री होईल.'),
        o('All over, crampy|पूरे पेट में, मरोड़ जैसा|संपूर्ण पोटात, मुरड्यासारखी', h= {'gastro': 3, 'ibs': 2}),
      ]),
      onsetQ(),
      durationQ([
        o('Less than 6 hours|6 घंटे से कम|6 तासांपेक्षा कमी'),
        o('6 to 24 hours|6 से 24 घंटे|6 ते 24 तास', h= {'appendicitis': 1}),
        o('1 to 7 days|1 से 7 दिन|1 ते 7 दिवस'),
        o('Comes and goes for weeks|हफ़्तों से आता-जाता|आठवड्यांपासून येते-जाते', lv= 1, h= {'ibs': 3, 'gastritis': 1},
            r= 'Recurring belly pain should be reviewed by a doctor.|बार-बार पेट दर्द की डॉक्टर से जाँच।|वारंवार पोटदुखीची डॉक्टरांकडून तपासणी.'),
      ]),
      Q('assoc', 'Any of these as well?|इनमें से कुछ और?|यापैकी आणखी काही?', [
        o('Fever|बुखार|ताप', lv= 1, h= {'appendicitis': 2, 'gastro': 1},
            r= 'Belly pain with fever should be checked by a doctor.|बुखार के साथ पेट दर्द - डॉक्टर से जाँच।|तापासह पोटदुखी - डॉक्टरांकडून तपासणी.'),
        o('Loose motions or vomiting|दस्त या उल्टी|जुलाब किंवा उलटी', h= {'gastro': 3}),
        o('Worse after oily or heavy meals|तला या भारी खाने के बाद बढ़ता है|तेलकट किंवा जड जेवणानंतर वाढते', h= {'gallstones': 2, 'dyspepsia': 2}),
        o('Burning, better with food or antacid|जलन, खाने या एंटासिड से आराम|जळजळ, अन्न किंवा अँटासिडने आराम', h= {'gastritis': 3, 'ulcer': 2}),
        o('Relieved after passing stool|मल त्याग के बाद आराम|शौचानंतर आराम', h= {'ibs': 3}),
        noneOpt(),
      ], multi= True),
      severityQ(severeLevel= 2),
      riskQ(),
    ],
    selfCare= [
      'Rest and take small, light meals.|आराम करें, थोड़ा-थोड़ा हल्का भोजन लें।|विश्रांती घ्या, थोडे-थोडे हलके अन्न घ्या.',
      'A warm water bottle on the belly can ease cramps.|पेट पर गर्म पानी की बोतल मरोड़ में आराम देती है।|पोटावर गरम पाण्याची पिशवी मुरड्यात आराम देते.',
      'Sip water or ORS regularly.|पानी या ORS नियमित पिएँ।|पाणी किंवा ORS नियमित प्या.',
      'Paracetamol can be used for mild pain; avoid it hiding severe or worsening pain.|हल्के दर्द में पैरासिटामोल ले सकते हैं; तेज़ या बढ़ते दर्द को इससे न छिपाएँ।|सौम्य वेदनेसाठी पॅरासिटामॉल घेता येते; तीव्र किंवा वाढणारी वेदना लपवू नका.',
    ],
    avoid= [
      'Avoid ibuprofen, aspirin or diclofenac - they can irritate the stomach.|आइबुप्रोफेन, एस्पिरिन या डाइक्लोफेनाक न लें - पेट में जलन बढ़ा सकते हैं।|आयबुप्रोफेन, ॲस्पिरिन किंवा डायक्लोफेनॅक टाळा - पोटात जळजळ वाढते.',
      'Avoid spicy, oily food, alcohol and smoking.|मसालेदार, तला भोजन, शराब और धूम्रपान से बचें।|तिखट, तेलकट अन्न, मद्य आणि धूम्रपान टाळा.',
    ],
    warning= [
      'Severe pain that keeps increasing|लगातार बढ़ता तेज़ दर्द|सतत वाढणारी तीव्र वेदना',
      'Hard, tender belly|सख़्त, दर्द वाला पेट|कडक, दुखणारे पोट',
      'Vomiting blood or black stools|खून की उल्टी या काला मल|रक्ताची उलटी किंवा काळी शौच',
      'Pain with sweating or spreading to the chest|पसीने के साथ दर्द या छाती तक फैलना|घामासह वेदना किंवा छातीपर्यंत पसरणे',
      'Pain during pregnancy|गर्भावस्था में दर्द|गर्भावस्थेत वेदना',
    ],
    consult=
        'See a doctor if pain is severe, lasts more than a day, keeps coming back, or comes with fever.|दर्द तेज़ हो, एक दिन से ज़्यादा रहे, बार-बार हो, या बुखार के साथ हो तो डॉक्टर को दिखाएँ।|वेदना तीव्र असल्यास, एका दिवसापेक्षा जास्त राहिल्यास, वारंवार होत असल्यास किंवा तापासह असल्यास डॉक्टरांना दाखवा.',
  ),

  # 8 --------------------------------------------------------- CONSTIPATION
  Module(
    id= 'constipation',
    icon= 'hourglass_bottom_outlined',
    name= 'Constipation|कब्ज़|बद्धकोष्ठता',
    desc= 'Hard or infrequent stools|सख़्त या कम बार मल|कडक किंवा क्वचित शौच',
    defaultExpl= 'functional_const',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Severe belly pain, swollen belly, not passing gas, vomiting|तेज़ पेट दर्द, फूला पेट, गैस न निकलना, उल्टी|तीव्र पोटदुखी, फुगलेले पोट, वायू न सुटणे, उलटी', lv= 3, r= _callNow, h= {'obstruction': 6}),
        o('Blood in stool or black stools|मल में खून या काला मल|शौचात रक्त किंवा काळी शौच', lv= 2,
            r= 'Blood in stool should be checked by a doctor soon.|मल में खून की जल्दी जाँच कराएँ।|शौचात रक्त असल्यास लवकर तपासणी करा.'),
        o('Unexplained weight loss|बिना कारण वज़न घटना|कारणाशिवाय वजन घटणे', lv= 1,
            r= 'Bowel changes with weight loss need medical evaluation.|वज़न घटने के साथ मल में बदलाव - जाँच ज़रूरी।|वजन घटण्यासह शौचातील बदल - तपासणी आवश्यक.'),
        noneOpt(),
      ], multi= True),
      durationQ([
        o('Less than 1 week|1 हफ़्ते से कम|1 आठवड्यापेक्षा कमी'),
        o('1 to 3 weeks|1 से 3 हफ़्ते|1 ते 3 आठवडे'),
        o('More than 3 weeks|3 हफ़्ते से ज़्यादा|3 आठवड्यांपेक्षा जास्त', lv= 1, h= {'ibs': 2},
            r= 'Constipation lasting more than 3 weeks should be reviewed.|3 हफ़्ते से ज़्यादा कब्ज़ की जाँच कराएँ।|3 आठवड्यांपेक्षा जास्त बद्धकोष्ठतेची तपासणी करा.'),
      ]),
      Q('habits', 'Which of these apply to you?|इनमें से क्या आप पर लागू होता है?|यापैकी काय तुम्हाला लागू होते?', [
        o('Low fibre diet (few fruits, vegetables, whole grains)|कम रेशेदार भोजन (कम फल, सब्ज़ी, साबुत अनाज)|कमी तंतुमय आहार (कमी फळे, भाज्या, धान्य)', h= {'functional_const': 3}),
        o('Drink less than 6 glasses of water a day|दिन में 6 गिलास से कम पानी|दिवसाला 6 ग्लासपेक्षा कमी पाणी', h= {'functional_const': 3}),
        o('Little physical activity|कम शारीरिक गतिविधि|कमी शारीरिक हालचाल', h= {'functional_const': 2}),
        o('Taking iron tablets, painkillers or antacids|आयरन, दर्द निवारक या एंटासिड ले रहे हैं|लोह, वेदनाशामक किंवा अँटासिड घेत आहात', h= {'med_const': 5}),
        o('Alternates with loose stools, worse with stress|दस्त के साथ बदलता, तनाव से बढ़ता|जुलाबासोबत आलटून-पालटून, ताणाने वाढते', h= {'ibs': 4}),
        noneOpt(),
      ], multi= True),
      Q('age', 'Are you over 50 and is this a new change in your bowel habit?|क्या आप 50 से अधिक हैं और यह मल त्याग में नया बदलाव है?|तुम्ही 50 पेक्षा जास्त वयाचे आहात आणि हा शौचातील नवीन बदल आहे का?', [
        o('Yes|हाँ|होय', lv= 1,
            r= 'A new change in bowel habit after 50 should be checked by a doctor.|50 के बाद मल में नया बदलाव - डॉक्टर से जाँच।|50 नंतर शौचातील नवीन बदल - डॉक्टरांकडून तपासणी.'),
        o('No|नहीं|नाही'),
      ]),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Increase fibre: fruits (papaya, guava), vegetables, whole grains, dals and isabgol.|रेशा बढ़ाएँ: फल (पपीता, अमरूद), सब्ज़ियाँ, साबुत अनाज, दालें, इसबगोल।|तंतुमय पदार्थ वाढवा: फळे (पपई, पेरू), भाज्या, धान्य, डाळी, इसबगोल.',
      'Drink 8-10 glasses of water a day unless your doctor has limited fluids.|डॉक्टर ने मना न किया हो तो दिन में 8-10 गिलास पानी पिएँ।|डॉक्टरांनी मर्यादा घातली नसल्यास दिवसाला 8-10 ग्लास पाणी प्या.',
      'Walk or exercise for 30 minutes daily.|रोज़ 30 मिनट चलें या व्यायाम करें।|दररोज 30 मिनिटे चाला किंवा व्यायाम करा.',
      'Do not ignore the urge, and keep a regular toilet time.|शौच की इच्छा को न टालें, नियमित समय रखें।|शौचाची इच्छा टाळू नका, नियमित वेळ ठेवा.',
    ],
    avoid= [
      'Avoid using stimulant laxatives daily for long periods without advice.|बिना सलाह लंबे समय तक रोज़ जुलाब न लें।|सल्ल्याशिवाय दीर्घकाळ रोज रेचक घेऊ नका.',
      'Avoid excess tea, coffee and processed food.|ज़्यादा चाय, कॉफ़ी और प्रोसेस्ड फूड से बचें।|जास्त चहा, कॉफी आणि प्रक्रिया केलेले अन्न टाळा.',
    ],
    warning= [
      'Severe pain with swollen belly and vomiting|तेज़ दर्द, फूला पेट और उल्टी|तीव्र वेदना, फुगलेले पोट आणि उलटी',
      'Blood in stool or black stools|मल में खून या काला मल|शौचात रक्त किंवा काळी शौच',
      'Unexplained weight loss|बिना कारण वज़न घटना|कारणाशिवाय वजन घटणे',
    ],
    consult=
        'See a doctor if constipation lasts over 3 weeks, there is blood, weight loss, or a new change after age 50.|कब्ज़ 3 हफ़्ते से ज़्यादा रहे, खून हो, वज़न घटे या 50 के बाद नया बदलाव हो तो डॉक्टर को दिखाएँ।|बद्धकोष्ठता 3 आठवड्यांपेक्षा जास्त राहिल्यास, रक्त, वजन घटणे किंवा 50 नंतर नवीन बदल असल्यास डॉक्टरांना दाखवा.',
  ),

  # 9 ---------------------------------------------------- ACIDITY/INDIGESTION
  Module(
    id= 'acidity',
    icon= 'local_fire_department_outlined',
    name= 'Acidity and indigestion|एसिडिटी और अपच|ॲसिडिटी आणि अपचन',
    desc= 'Heartburn, sour burps or bloating|सीने में जलन, खट्टी डकार या पेट फूलना|छातीत जळजळ, आंबट ढेकर किंवा पोट फुगणे',
    defaultExpl= 'dyspepsia',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Chest pain with sweating, breathlessness or pain in arm/jaw|पसीना, साँस फूलना या बाँह/जबड़े दर्द के साथ छाती दर्द|घाम, धाप किंवा हात/जबड्यात वेदनेसह छातीत दुखणे', lv= 3, r= _callNow, h= {'heart_risk': 6}),
        o('Vomiting blood or black stools|खून की उल्टी या काला मल|रक्ताची उलटी किंवा काळी शौच', lv= 3, r= _callNow, h= {'ulcer': 5}),
        o('Difficulty swallowing or food getting stuck|निगलने में दिक्कत या खाना अटकना|गिळण्यास त्रास किंवा अन्न अडकणे', lv= 1,
            r= 'Trouble swallowing should be evaluated by a doctor.|निगलने में दिक्कत की डॉक्टर से जाँच।|गिळण्याच्या त्रासाची डॉक्टरांकडून तपासणी.'),
        o('Unexplained weight loss or persistent vomiting|बिना कारण वज़न घटना या लगातार उल्टी|कारणाशिवाय वजन घटणे किंवा सतत उलटी', lv= 1,
            r= 'These symptoms with indigestion need medical evaluation.|अपच के साथ ये लक्षण - जाँच ज़रूरी।|अपचनासह ही लक्षणे - तपासणी आवश्यक.'),
        noneOpt(),
      ], multi= True),
      Q('pattern', 'What do you notice most?|सबसे ज़्यादा क्या महसूस होता है?|सर्वात जास्त काय जाणवते?', [
        o('Burning behind the breastbone after meals or lying down|खाने या लेटने के बाद सीने में जलन|जेवणानंतर किंवा झोपल्यावर छातीत जळजळ', h= {'gerd': 4}),
        o('Sour taste or acid coming up into the mouth|मुँह में खट्टा स्वाद या एसिड आना|तोंडात आंबट चव किंवा आम्ल येणे', h= {'gerd': 3}),
        o('Burning pain in upper stomach|ऊपरी पेट में जलन वाला दर्द|वरच्या पोटात जळजळणारी वेदना', h= {'gastritis': 3, 'ulcer': 1}),
        o('Fullness, bloating and burping after eating|खाने के बाद भारीपन, पेट फूलना, डकार|जेवणानंतर जडपणा, पोट फुगणे, ढेकर', h= {'dyspepsia': 4}),
      ]),
      Q('freq', 'How often does it happen?|यह कितनी बार होता है?|हे किती वेळा होते?', [
        o('Occasionally|कभी-कभी|कधीकधी'),
        o('2 or more times a week|हफ़्ते में 2 या अधिक बार|आठवड्यातून 2 किंवा अधिक वेळा', lv= 1, h= {'gerd': 2},
            r= 'Frequent acidity is worth reviewing with a doctor.|बार-बार एसिडिटी के बारे में डॉक्टर से बात करें।|वारंवार ॲसिडिटीबद्दल डॉक्टरांशी बोला.'),
        o('Daily for more than a month|एक महीने से ज़्यादा रोज़|एका महिन्यापेक्षा जास्त दररोज', lv= 1, h= {'gerd': 2, 'ulcer': 1},
            r= 'Daily symptoms for over a month need medical evaluation.|एक महीने से ज़्यादा रोज़ लक्षण - जाँच ज़रूरी।|महिन्यापेक्षा जास्त दररोज लक्षणे - तपासणी आवश्यक.'),
      ]),
      Q('triggers', 'Any of these triggers?|इनमें से कोई कारण?|यापैकी कोणते कारण?', [
        o('Spicy, oily or late-night meals|मसालेदार, तला या देर रात भोजन|तिखट, तेलकट किंवा उशिरा रात्रीचे जेवण', h= {'gerd': 2, 'dyspepsia': 1}),
        o('Painkillers like ibuprofen or aspirin|आइबुप्रोफेन या एस्पिरिन जैसी दर्द निवारक|आयबुप्रोफेन किंवा ॲस्पिरिनसारखी वेदनाशामके', lv= 1, h= {'gastritis': 3, 'ulcer': 2},
            r= 'Painkillers can damage the stomach lining; discuss alternatives with a doctor.|दर्द निवारक पेट को नुकसान पहुँचा सकते हैं; डॉक्टर से विकल्प पूछें।|वेदनाशामके पोटाला इजा करू शकतात; डॉक्टरांशी पर्याय विचारा.'),
        o('Smoking, alcohol, tea or coffee|धूम्रपान, शराब, चाय या कॉफ़ी|धूम्रपान, मद्य, चहा किंवा कॉफी', h= {'gastritis': 2, 'gerd': 1}),
        o('Stress or irregular meals|तनाव या अनियमित भोजन|ताण किंवा अनियमित जेवण', h= {'dyspepsia': 2, 'gastritis': 1}),
        noneOpt(),
      ], multi= True),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Eat smaller meals and finish dinner 2-3 hours before lying down.|कम मात्रा में भोजन करें, लेटने से 2-3 घंटे पहले रात का खाना खा लें।|कमी प्रमाणात जेवा, झोपण्याच्या 2-3 तास आधी रात्रीचे जेवण करा.',
      'Raise the head end of your bed slightly.|बिस्तर का सिरहाना थोड़ा ऊँचा करें।|पलंगाचे डोक्याकडील टोक थोडे उंच करा.',
      'An over-the-counter antacid can relieve occasional heartburn - follow the label.|कभी-कभार जलन में एंटासिड ले सकते हैं - लेबल पढ़ें।|कधीकधी जळजळीसाठी अँटासिड घेता येते - लेबल वाचा.',
      'Cold milk or buttermilk may soothe mild symptoms.|ठंडा दूध या छाछ हल्के लक्षणों में आराम दे सकता है।|थंड दूध किंवा ताक सौम्य लक्षणांत आराम देऊ शकते.',
    ],
    avoid= [
      'Avoid painkillers like ibuprofen, aspirin or diclofenac on an empty stomach.|ख़ाली पेट आइबुप्रोफेन, एस्पिरिन या डाइक्लोफेनाक न लें।|उपाशीपोटी आयबुप्रोफेन, ॲस्पिरिन किंवा डायक्लोफेनॅक घेऊ नका.',
      'Avoid lying down soon after eating, tight clothing, smoking and alcohol.|खाने के तुरंत बाद लेटना, तंग कपड़े, धूम्रपान और शराब से बचें।|जेवणानंतर लगेच झोपणे, घट्ट कपडे, धूम्रपान आणि मद्य टाळा.',
    ],
    warning= [
      'Chest pain with sweating or breathlessness - may be the heart|पसीने या साँस फूलने के साथ छाती दर्द - हृदय हो सकता है|घाम किंवा धापेसह छातीत दुखणे - हृदय असू शकते',
      'Vomiting blood or black stools|खून की उल्टी या काला मल|रक्ताची उलटी किंवा काळी शौच',
      'Difficulty swallowing or weight loss|निगलने में दिक्कत या वज़न घटना|गिळण्यास त्रास किंवा वजन घटणे',
    ],
    consult=
        'See a doctor if symptoms occur twice a week or more, last over a month, or do not improve with lifestyle changes.|लक्षण हफ़्ते में 2 या अधिक बार हों, एक महीने से ज़्यादा रहें, या जीवनशैली बदलने से न सुधरें तो डॉक्टर को दिखाएँ।|लक्षणे आठवड्यातून 2 किंवा अधिक वेळा, महिन्यापेक्षा जास्त किंवा जीवनशैली बदलूनही न सुधारल्यास डॉक्टरांना दाखवा.',
  ),

  # 10 ----------------------------------------------------------- SKIN/RASH
  Module(
    id= 'skin',
    icon= 'back_hand_outlined',
    name= 'Skin problems and rashes|त्वचा समस्या और चकत्ते|त्वचेच्या समस्या आणि पुरळ',
    desc= 'Rash, itching, spots or redness|चकत्ते, खुजली, दाने या लाली|पुरळ, खाज, डाग किंवा लालसरपणा',
    defaultExpl= 'eczema',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Swelling of face, lips or tongue, or difficulty breathing|चेहरे, होंठ या जीभ में सूजन, या साँस में दिक्कत|चेहरा, ओठ किंवा जीभ सुजणे, किंवा श्वासास त्रास', lv= 3, r= _callNow, h= {'anaphylaxis': 7}),
        o('Rash with fever that does not fade when pressed|बुखार के साथ दबाने पर न मिटने वाले चकत्ते|तापासह दाबल्यावर न जाणारे पुरळ', lv= 3, r= _callNow, h= {'meningitis': 4}),
        o('Blisters, peeling skin or mouth sores after a new medicine|नई दवा के बाद छाले, त्वचा छिलना या मुँह में छाले|नवीन औषधानंतर फोड, त्वचा सोलणे किंवा तोंडात व्रण', lv= 3, r= _callNow, h= {'drug_reaction': 7}),
        o('Red, hot, swollen area spreading quickly|लाल, गर्म, सूजा हिस्सा तेज़ी से फैलना|लाल, गरम, सुजलेला भाग वेगाने पसरणे', lv= 2, h= {'cellulitis': 5},
            r= 'Spreading red, warm skin may be an infection needing prompt treatment.|फैलती लाल गर्म त्वचा संक्रमण हो सकती है - जल्दी इलाज।|पसरणारी लाल गरम त्वचा संसर्ग असू शकतो - लवकर उपचार.'),
        noneOpt(),
      ], multi= True),
      Q('look', 'What does it look like?|यह कैसा दिखता है?|हे कसे दिसते?', [
        o('Raised, itchy welts that come and go|उभरे, खुजली वाले दाने जो आते-जाते हैं|उठलेले, खाज येणारे गांधी जे येतात-जातात', h= {'urticaria': 5}),
        o('Dry, scaly, itchy patches|सूखे, पपड़ीदार, खुजली वाले चकत्ते|कोरडे, खवलेदार, खाज येणारे चट्टे', h= {'eczema': 4}),
        o('Ring-shaped patch with a clearer centre|बीच में साफ़, गोल घेरे वाला चकत्ता|मध्यभागी स्वच्छ, गोलाकार चट्टा', h= {'fungal': 5}),
        o('Painful blisters in a band on one side|एक तरफ़ पट्टी में दर्दनाक छाले|एका बाजूला पट्ट्यात वेदनादायक फोड', lv= 1, h= {'shingles': 6},
            r= 'Shingles is best treated early - see a doctor within 3 days.|दाद (शिंगल्स) का इलाज जल्दी बेहतर - 3 दिन में डॉक्टर।|नागीण लवकर उपचाराने बरी - 3 दिवसांत डॉक्टर.'),
        o('Rash only where skin touched something (soap, metal, plant)|सिर्फ़ वहाँ जहाँ किसी चीज़ से छुआ (साबुन, धातु, पौधा)|फक्त जिथे एखाद्या वस्तूचा स्पर्श झाला (साबण, धातू, वनस्पती)', h= {'contact_derm': 5}),
        o('Tiny itchy bumps, worse at night, between fingers|उंगलियों के बीच छोटे खुजली वाले दाने, रात में ज़्यादा|बोटांमध्ये लहान खाज येणारे फोड, रात्री जास्त', h= {'scabies': 5}),
      ]),
      durationQ([
        o('Less than 2 days|2 दिन से कम|2 दिवसांपेक्षा कमी', h= {'urticaria': 1, 'contact_derm': 1}),
        o('2 days to 2 weeks|2 दिन से 2 हफ़्ते|2 दिवस ते 2 आठवडे'),
        o('More than 2 weeks|2 हफ़्ते से ज़्यादा|2 आठवड्यांपेक्षा जास्त', lv= 1, h= {'eczema': 1, 'fungal': 1},
            r= 'A rash lasting more than 2 weeks is worth showing to a doctor.|2 हफ़्ते से ज़्यादा चकत्ते डॉक्टर को दिखाएँ।|2 आठवड्यांपेक्षा जास्त पुरळ डॉक्टरांना दाखवा.'),
      ]),
      Q('assoc', 'Any of these?|इनमें से कुछ?|यापैकी काही?', [
        o('Started after a new food, medicine or insect bite|नए भोजन, दवा या कीड़े के काटने के बाद शुरू|नवीन अन्न, औषध किंवा कीटकदंशानंतर सुरू', lv= 1, h= {'urticaria': 3},
            r= 'Note the possible trigger and tell your doctor; avoid it until reviewed.|संभावित कारण नोट करें और डॉक्टर को बताएँ।|संभाव्य कारण नोंदवा आणि डॉक्टरांना सांगा.'),
        o('Family members also itchy|परिवार के सदस्यों को भी खुजली|कुटुंबातील सदस्यांनाही खाज', h= {'scabies': 4}),
        o('Pus, crusts or oozing|मवाद, पपड़ी या रिसाव|पू, खपली किंवा स्राव', lv= 1, h= {'cellulitis': 2},
            r= 'Oozing or pus may mean infection; a doctor should look at it.|रिसाव या मवाद संक्रमण हो सकता है; डॉक्टर देखें।|स्राव किंवा पू संसर्ग असू शकतो; डॉक्टरांनी पाहावे.'),
        o('Fever|बुखार|ताप', lv= 1, h= {'viral_arthritis': 1, 'cellulitis': 1},
            r= 'A rash with fever should be checked by a doctor.|बुखार के साथ चकत्ते - डॉक्टर से जाँच।|तापासह पुरळ - डॉक्टरांकडून तपासणी.'),
        noneOpt(),
      ], multi= True),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Keep the skin clean and dry; wear loose cotton clothes.|त्वचा साफ़ और सूखी रखें; ढीले सूती कपड़े पहनें।|त्वचा स्वच्छ व कोरडी ठेवा; सैल सुती कपडे घाला.',
      'Use a fragrance-free moisturiser for dry, itchy skin.|सूखी खुजली वाली त्वचा पर बिना ख़ुशबू वाला मॉइस्चराइज़र लगाएँ।|कोरड्या खाज येणाऱ्या त्वचेवर सुगंधरहित मॉइश्चरायझर लावा.',
      'Cool compresses or calamine lotion can ease itching.|ठंडी पट्टी या कैलामाइन लोशन खुजली में आराम देते हैं।|थंड पट्टी किंवा कॅलामाइन लोशन खाजेत आराम देतात.',
      'Avoid the suspected trigger (new soap, cosmetic, food or medicine).|संदिग्ध कारण से बचें (नया साबुन, कॉस्मेटिक, भोजन या दवा)।|संशयित कारण टाळा (नवीन साबण, सौंदर्यप्रसाधन, अन्न किंवा औषध).',
      'Wash bedding and clothes in hot water if scabies or fungal infection is suspected.|स्केबीज़ या फंगल की आशंका हो तो बिस्तर-कपड़े गर्म पानी में धोएँ।|खरूज किंवा बुरशीची शंका असल्यास अंथरूण-कपडे गरम पाण्यात धुवा.',
    ],
    avoid= [
      'Avoid scratching - keep nails short.|खुजलाने से बचें - नाख़ून छोटे रखें।|खाजवणे टाळा - नखे लहान ठेवा.',
      'Do not apply steroid creams on the face or on fungal rashes without advice.|बिना सलाह चेहरे या फंगल चकत्तों पर स्टेरॉयड क्रीम न लगाएँ।|सल्ल्याशिवाय चेहऱ्यावर किंवा बुरशीजन्य पुरळावर स्टेरॉइड क्रीम लावू नका.',
      'Avoid sharing towels and clothes.|तौलिए और कपड़े साझा न करें।|टॉवेल आणि कपडे सामायिक करू नका.',
    ],
    warning= [
      'Swelling of lips, face or tongue, or breathing difficulty|होंठ, चेहरा या जीभ सूजना, या साँस में दिक्कत|ओठ, चेहरा किंवा जीभ सुजणे, किंवा श्वासास त्रास',
      'Blistering or peeling skin after a medicine|दवा के बाद छाले या त्वचा छिलना|औषधानंतर फोड किंवा त्वचा सोलणे',
      'Rash with high fever, or that does not fade when pressed|तेज़ बुखार के साथ या दबाने पर न मिटने वाले चकत्ते|जास्त तापासह किंवा दाबल्यावर न जाणारे पुरळ',
      'Rapidly spreading red, hot, painful skin|तेज़ी से फैलती लाल, गर्म, दर्द वाली त्वचा|वेगाने पसरणारी लाल, गरम, दुखणारी त्वचा',
    ],
    consult=
        'See a doctor if a rash lasts more than 2 weeks, keeps spreading, has pus, or follows a new medicine.|चकत्ते 2 हफ़्ते से ज़्यादा रहें, फैलते रहें, मवाद हो या नई दवा के बाद हों तो डॉक्टर को दिखाएँ।|पुरळ 2 आठवड्यांपेक्षा जास्त राहिल्यास, पसरत राहिल्यास, पू असल्यास किंवा नवीन औषधानंतर आल्यास डॉक्टरांना दाखवा.',
  ),

  # 11 ------------------------------------------------------------ BACK PAIN
  Module(
    id= 'back',
    icon= 'airline_seat_recline_normal_outlined',
    name= 'Back pain|कमर दर्द|पाठदुखी',
    desc= 'Pain in the upper or lower back|ऊपरी या निचली पीठ में दर्द|वरच्या किंवा खालच्या पाठीत वेदना',
    defaultExpl= 'muscle_strain',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Loss of bladder or bowel control|पेशाब या मल पर नियंत्रण खोना|लघवी किंवा शौचावरील नियंत्रण जाणे', lv= 3, r= _callNow),
        o('Numbness around the groin or buttocks|जांघों के बीच या कूल्हों के आसपास सुन्नपन|जांघेत किंवा नितंबांभोवती बधिरपणा', lv= 3, r= _callNow),
        o('New weakness in one or both legs|एक या दोनों पैरों में नई कमज़ोरी|एका किंवा दोन्ही पायांत नवीन अशक्तपणा', lv= 2,
            r= 'Leg weakness with back pain needs urgent examination.|कमर दर्द के साथ पैर की कमज़ोरी - तुरंत जाँच।|पाठदुखीसह पायांतील अशक्तपणा - तातडीने तपासणी.'),
        o('After a fall or accident|गिरने या दुर्घटना के बाद|पडल्यानंतर किंवा अपघातानंतर', lv= 2, h= {'sprain': 2},
            r= 'Back pain after an injury may need an X-ray.|चोट के बाद कमर दर्द में एक्स-रे की ज़रूरत हो सकती है।|दुखापतीनंतर पाठदुखीसाठी एक्स-रे लागू शकतो.'),
        o('Fever with back pain|कमर दर्द के साथ बुखार|पाठदुखीसह ताप', lv= 2, h= {'kidney': 3},
            r= 'Fever with back pain can mean infection and needs prompt review.|बुखार के साथ कमर दर्द संक्रमण हो सकता है।|तापासह पाठदुखी संसर्ग असू शकतो.'),
        noneOpt(),
      ], multi= True),
      durationQ([
        o('Less than 6 weeks|6 हफ़्ते से कम|6 आठवड्यांपेक्षा कमी', h= {'muscle_strain': 2}),
        o('6 to 12 weeks|6 से 12 हफ़्ते|6 ते 12 आठवडे', lv= 1,
            r= 'Back pain beyond 6 weeks should be reviewed by a doctor or physiotherapist.|6 हफ़्ते से ज़्यादा कमर दर्द - डॉक्टर या फ़िज़ियोथेरेपिस्ट।|6 आठवड्यांपेक्षा जास्त पाठदुखी - डॉक्टर किंवा फिजिओथेरपिस्ट.'),
        o('More than 3 months|3 महीने से ज़्यादा|3 महिन्यांपेक्षा जास्त', lv= 1, h= {'posture': 2},
            r= 'Long-standing back pain benefits from a medical review.|लंबे समय से कमर दर्द - डॉक्टर से जाँच फ़ायदेमंद।|दीर्घकालीन पाठदुखी - वैद्यकीय तपासणी उपयुक्त.'),
      ]),
      Q('pattern', 'Which describes it best?|कौन सा सबसे सही है?|कोणते सर्वात योग्य आहे?', [
        o('Started after lifting, bending or exercise|उठाने, झुकने या व्यायाम के बाद शुरू|उचलणे, वाकणे किंवा व्यायामानंतर सुरू', h= {'muscle_strain': 4}),
        o('Pain shooting down one leg, with tingling|एक पैर में नीचे जाता दर्द, झनझनाहट के साथ|एका पायात खाली जाणारी वेदना, मुंग्यांसह', lv= 1, h= {'sciatica': 5},
            r= 'Nerve pain down the leg is worth a medical review.|पैर में नस का दर्द - डॉक्टर से जाँच।|पायातील नसेची वेदना - वैद्यकीय तपासणी.'),
        o('Pain in the side/flank with urine problems|पेशाब की समस्या के साथ बगल में दर्द|लघवीच्या त्रासासह कुशीत वेदना', lv= 1, h= {'kidney': 5},
            r= 'Side pain with urine symptoms may be a kidney stone or infection.|पेशाब की समस्या के साथ बगल का दर्द पथरी या संक्रमण हो सकता है।|लघवीच्या त्रासासह कुशीतील वेदना खडा किंवा संसर्ग असू शकतो.'),
        o('Worse after long sitting or desk work|लंबे समय बैठने या डेस्क काम के बाद बढ़ता|दीर्घकाळ बसल्यानंतर किंवा डेस्क कामानंतर वाढते', h= {'posture': 4}),
      ]),
      Q('history', 'Any of these in your history?|आपके इतिहास में इनमें से कुछ?|तुमच्या इतिहासात यापैकी काही?', [
        o('Cancer, or unexplained weight loss|कैंसर, या बिना कारण वज़न घटना|कर्करोग, किंवा कारणाशिवाय वजन घटणे', lv= 2,
            r= 'Back pain with a history of cancer or weight loss needs prompt evaluation.|कैंसर या वज़न घटने के इतिहास के साथ कमर दर्द - जल्दी जाँच।|कर्करोग किंवा वजन घटण्याच्या इतिहासासह पाठदुखी - लवकर तपासणी.'),
        o('Long-term steroid use or weak bones (osteoporosis)|लंबे समय तक स्टेरॉयड या कमज़ोर हड्डियाँ|दीर्घकाळ स्टेरॉइड किंवा कमकुवत हाडे', lv= 1,
            r= 'Weak bones raise the chance of a fracture - get checked.|कमज़ोर हड्डियों में फ्रैक्चर का खतरा - जाँच कराएँ।|कमकुवत हाडांमुळे अस्थिभंगाचा धोका - तपासणी करा.'),
        noneOpt(),
      ], multi= True),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Stay gently active - short walks help more than bed rest.|हल्का सक्रिय रहें - बिस्तर पर आराम से ज़्यादा छोटी सैर मदद करती है।|हलके सक्रिय राहा - अंथरुणात पडून राहण्यापेक्षा थोडे चालणे उपयोगी.',
      'Use a warm compress for 15-20 minutes a few times a day.|दिन में कुछ बार 15-20 मिनट गर्म सेंक करें।|दिवसातून काही वेळा 15-20 मिनिटे गरम शेक द्या.',
      _paracetamol,
      'Sit with back support, take breaks every 30-45 minutes, and lift with your knees bent.|पीठ को सहारा देकर बैठें, हर 30-45 मिनट में ब्रेक लें, घुटने मोड़कर उठाएँ।|पाठीला आधार देऊन बसा, दर 30-45 मिनिटांनी विश्रांती घ्या, गुडघे वाकवून उचला.',
    ],
    avoid= [
      'Avoid heavy lifting and sudden twisting until the pain settles.|दर्द ठीक होने तक भारी वज़न और अचानक मुड़ने से बचें।|वेदना कमी होईपर्यंत जड उचलणे व अचानक वळणे टाळा.',
      'Avoid long periods of bed rest.|लंबे समय तक बिस्तर पर आराम न करें।|दीर्घकाळ अंथरुणात पडून राहू नका.',
    ],
    warning= [
      'Loss of bladder or bowel control|पेशाब या मल पर नियंत्रण खोना|लघवी किंवा शौचावरील नियंत्रण जाणे',
      'Numbness around the groin or new leg weakness|जांघों के बीच सुन्नपन या पैर में नई कमज़ोरी|जांघेत बधिरपणा किंवा पायात नवीन अशक्तपणा',
      'Fever with back pain|कमर दर्द के साथ बुखार|पाठदुखीसह ताप',
      'Pain after a fall or injury|गिरने या चोट के बाद दर्द|पडल्यानंतर किंवा दुखापतीनंतर वेदना',
    ],
    consult=
        'See a doctor if pain lasts beyond 6 weeks, spreads down the leg, wakes you at night, or follows an injury.|दर्द 6 हफ़्ते से ज़्यादा रहे, पैर में जाए, रात में जगाए, या चोट के बाद हो तो डॉक्टर को दिखाएँ।|वेदना 6 आठवड्यांपेक्षा जास्त राहिल्यास, पायात गेल्यास, रात्री जाग आणल्यास किंवा दुखापतीनंतर असल्यास डॉक्टरांना दाखवा.',
  ),

  # 12 ----------------------------------------------------------- JOINT PAIN
  Module(
    id= 'joint',
    icon= 'directions_walk_outlined',
    name= 'Joint pain|जोड़ों का दर्द|सांधेदुखी',
    desc= 'Pain, stiffness or swelling in joints|जोड़ों में दर्द, अकड़न या सूजन|सांध्यांमध्ये वेदना, ताठरता किंवा सूज',
    defaultExpl= 'osteoarthritis',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('A single hot, red, swollen joint with fever|बुखार के साथ एक गर्म, लाल, सूजा जोड़|तापासह एक गरम, लाल, सुजलेला सांधा', lv= 2, h= {'septic_joint': 6},
            r= 'A hot swollen joint with fever may be infected and needs urgent care.|बुखार के साथ गर्म सूजा जोड़ संक्रमित हो सकता है - तुरंत इलाज।|तापासह गरम सुजलेला सांधा संसर्गित असू शकतो - तातडीचे उपचार.'),
        o('Cannot bear weight or joint looks deformed after injury|चोट के बाद वज़न न उठा पाना या जोड़ टेढ़ा दिखना|दुखापतीनंतर भार न देता येणे किंवा सांधा वाकडा दिसणे', lv= 2, h= {'sprain': 5},
            r= 'You may need an X-ray to rule out a fracture or dislocation.|फ्रैक्चर या खिसकने की जाँच के लिए एक्स-रे की ज़रूरत हो सकती है।|अस्थिभंग किंवा सांधा सरकल्याची तपासणी करण्यासाठी एक्स-रे लागू शकतो.'),
        noneOpt(),
      ], multi= True),
      Q('which', 'How many joints are affected?|कितने जोड़ प्रभावित हैं?|किती सांधे प्रभावित आहेत?', [
        o('One joint|एक जोड़|एक सांधा', h= {'gout': 1, 'sprain': 1, 'osteoarthritis': 1}),
        o('Two to four joints|दो से चार जोड़|दोन ते चार सांधे', h= {'osteoarthritis': 1, 'viral_arthritis': 1}),
        o('Many joints on both sides of the body|शरीर के दोनों ओर कई जोड़|शरीराच्या दोन्ही बाजूंचे अनेक सांधे', lv= 1, h= {'rheumatoid': 3, 'viral_arthritis': 2},
            r= 'Pain in many joints should be assessed by a doctor.|कई जोड़ों में दर्द की डॉक्टर से जाँच कराएँ।|अनेक सांध्यांतील वेदनेची डॉक्टरांकडून तपासणी करा.'),
      ]),
      Q('pattern', 'Which describes it best?|कौन सा सबसे सही है?|कोणते सर्वात योग्य आहे?', [
        o('Knee or hip pain worse with walking, better with rest|चलने से बढ़ता, आराम से घटता घुटने/कूल्हे का दर्द|चालल्याने वाढणारी, विश्रांतीने कमी होणारी गुडघा/कंबर वेदना', h= {'osteoarthritis': 4}),
        o('Morning stiffness lasting more than 30 minutes|सुबह 30 मिनट से ज़्यादा अकड़न|सकाळी 30 मिनिटांपेक्षा जास्त ताठरता', lv= 1, h= {'rheumatoid': 4},
            r= 'Long morning stiffness suggests inflammation - a blood test may help.|सुबह लंबी अकड़न सूजन का संकेत - रक्त जाँच मदद करेगी।|सकाळची दीर्घ ताठरता दाहाचे लक्षण - रक्त तपासणी उपयोगी.'),
        o('Sudden severe pain, often the big toe|अचानक तेज़ दर्द, अक्सर पैर का अंगूठा|अचानक तीव्र वेदना, बहुधा पायाचा अंगठा', lv= 1, h= {'gout': 5},
            r= 'Gout needs a doctor to confirm and treat.|गाउट की पुष्टि और इलाज डॉक्टर करेंगे।|गाउटची खात्री व उपचार डॉक्टर करतील.'),
        o('Started after a twist, fall or overuse|मुड़ने, गिरने या ज़्यादा प्रयोग के बाद शुरू|मुरगळणे, पडणे किंवा अतिवापरानंतर सुरू', h= {'sprain': 4}),
        o('Came with or after a fever and rash|बुखार और चकत्तों के साथ या बाद में|ताप व पुरळासह किंवा नंतर', lv= 1, h= {'viral_arthritis': 5},
            r= 'Joint pain after fever (e.g. chikungunya or dengue) is confirmed by a blood test.|बुखार के बाद जोड़ दर्द (चिकनगुनिया/डेंगू) - रक्त जाँच से पुष्टि।|तापानंतर सांधेदुखी (चिकनगुनिया/डेंग्यू) - रक्त तपासणीने निश्चिती.'),
      ]),
      durationQ([
        o('Less than 2 weeks|2 हफ़्ते से कम|2 आठवड्यांपेक्षा कमी', h= {'sprain': 1}),
        o('2 to 6 weeks|2 से 6 हफ़्ते|2 ते 6 आठवडे'),
        o('More than 6 weeks|6 हफ़्ते से ज़्यादा|6 आठवड्यांपेक्षा जास्त', lv= 1, h= {'osteoarthritis': 1, 'rheumatoid': 1},
            r= 'Joint pain for more than 6 weeks should be reviewed.|6 हफ़्ते से ज़्यादा जोड़ दर्द की जाँच कराएँ।|6 आठवड्यांपेक्षा जास्त सांधेदुखीची तपासणी करा.'),
      ]),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Rest the joint but keep it gently moving; apply ice (wrapped in cloth) for 15 minutes after an injury.|जोड़ को आराम दें पर हल्का हिलाते रहें; चोट के बाद कपड़े में लपेटी बर्फ़ 15 मिनट लगाएँ।|सांध्याला विश्रांती द्या पण हलके हलवत राहा; दुखापतीनंतर कापडात गुंडाळलेला बर्फ 15 मिनिटे लावा.',
      'For long-standing stiffness, warm compresses and gentle exercise help.|पुरानी अकड़न में गर्म सेंक और हल्का व्यायाम मदद करते हैं।|जुन्या ताठरतेसाठी गरम शेक आणि हलका व्यायाम उपयोगी.',
      _paracetamol,
      'Maintain a healthy weight to reduce load on knees and hips.|घुटनों-कूल्हों पर भार कम करने के लिए वज़न नियंत्रित रखें।|गुडघे-कंबरेवरील भार कमी करण्यासाठी वजन नियंत्रित ठेवा.',
    ],
    avoid= [
      'Avoid activities that clearly worsen the pain until it settles.|दर्द ठीक होने तक दर्द बढ़ाने वाली गतिविधियों से बचें।|वेदना कमी होईपर्यंत वेदना वाढवणाऱ्या हालचाली टाळा.',
      'Avoid regular painkillers like ibuprofen without advice, especially with stomach, kidney or heart problems.|बिना सलाह नियमित आइबुप्रोफेन न लें, ख़ासकर पेट, गुर्दे या हृदय रोग में।|सल्ल्याशिवाय नियमित आयबुप्रोफेन घेऊ नका, विशेषतः पोट, मूत्रपिंड किंवा हृदयविकारात.',
    ],
    warning= [
      'Hot, swollen joint with fever|बुखार के साथ गर्म, सूजा जोड़|तापासह गरम, सुजलेला सांधा',
      'Unable to bear weight or deformed joint after injury|चोट के बाद वज़न न उठा पाना या टेढ़ा जोड़|दुखापतीनंतर भार न देता येणे किंवा वाकडा सांधा',
      'Rapidly increasing swelling|तेज़ी से बढ़ती सूजन|वेगाने वाढणारी सूज',
    ],
    consult=
        'See a doctor if many joints are involved, stiffness lasts long in the mornings, pain lasts beyond 6 weeks, or follows fever.|कई जोड़ प्रभावित हों, सुबह देर तक अकड़न रहे, दर्द 6 हफ़्ते से ज़्यादा रहे, या बुखार के बाद हो तो डॉक्टर को दिखाएँ।|अनेक सांधे प्रभावित असल्यास, सकाळी दीर्घ ताठरता असल्यास, वेदना 6 आठवड्यांपेक्षा जास्त असल्यास किंवा तापानंतर असल्यास डॉक्टरांना दाखवा.',
  ),

  # 13 ------------------------------------------------------------ DIZZINESS
  Module(
    id= 'dizziness',
    icon= 'blur_on_outlined',
    name= 'Dizziness|चक्कर आना|चक्कर येणे',
    desc= 'Light-headed, spinning or unsteady|हल्कापन, घूमना या अस्थिरता|हलकेपणा, गरगरणे किंवा तोल जाणे',
    defaultExpl= 'orthostatic',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Face droop, arm weakness or slurred speech|चेहरा टेढ़ा, हाथ कमज़ोर या बोलने में दिक्कत|चेहरा वाकडा, हात कमजोर किंवा अडखळत बोलणे', lv= 3, r= _callNow, h= {'stroke_risk': 7}),
        o('Chest pain, palpitations or breathlessness|छाती दर्द, धड़कन तेज़ या साँस फूलना|छातीत दुखणे, धडधड किंवा धाप', lv= 3, r= _callNow, h= {'heart_risk': 5}),
        o('Fainted or blacked out|बेहोश हुए|बेशुद्ध झालात', lv= 2,
            r= 'Fainting should be evaluated by a doctor promptly.|बेहोशी की जल्दी डॉक्टरी जाँच ज़रूरी।|बेशुद्धीची लवकर डॉक्टरी तपासणी आवश्यक.'),
        o('Sudden severe headache or double vision|अचानक तेज़ सिरदर्द या दोहरा दिखना|अचानक तीव्र डोकेदुखी किंवा दुहेरी दिसणे', lv= 3, r= _callNow, h= {'stroke_risk': 3}),
        noneOpt(),
      ], multi= True),
      Q('type', 'What does the dizziness feel like?|चक्कर कैसा लगता है?|चक्कर कसा जाणवतो?', [
        o('Room spinning, worse when turning the head or lying down|कमरा घूमता है, सिर घुमाने या लेटने पर ज़्यादा|खोली फिरते, डोके फिरवल्यावर किंवा झोपल्यावर जास्त', h= {'bppv': 5}),
        o('Light-headed when standing up quickly|जल्दी खड़े होने पर हल्कापन|पटकन उभे राहिल्यावर हलकेपणा', h= {'orthostatic': 4}),
        o('Spinning with ringing in ear or reduced hearing|कान में आवाज़ या कम सुनाई के साथ घूमना|कानात आवाज किंवा कमी ऐकू येण्यासह गरगरणे', lv= 1, h= {'inner_ear': 5},
            r= 'Ear symptoms with vertigo should be checked by a doctor.|चक्कर के साथ कान के लक्षण - डॉक्टर से जाँच।|भोवळीसह कानाची लक्षणे - डॉक्टरांकडून तपासणी.'),
        o('Generally weak and unsteady|आमतौर पर कमज़ोर और अस्थिर|सर्वसाधारणपणे अशक्त आणि अस्थिर', h= {'anaemia': 2, 'mild_dehyd': 2}),
      ]),
      Q('assoc', 'Any of these?|इनमें से कुछ?|यापैकी काही?', [
        o('Not eaten or drunk enough today|आज पर्याप्त खाया-पिया नहीं|आज पुरेसे खाल्ले-प्यायले नाही', h= {'mild_dehyd': 3, 'hypoglycemia': 2}),
        o('On diabetes medicines and feel shaky or sweaty|डायबिटीज़ की दवा और काँपना या पसीना|मधुमेहाची औषधे आणि थरथर किंवा घाम', lv= 2, h= {'hypoglycemia': 6},
            r= 'Possible low sugar: take 15 g of sugar (3 teaspoons or a glass of juice) now and check your sugar.|संभावित कम शुगर: अभी 15 g चीनी (3 चम्मच या एक गिलास जूस) लें और शुगर जाँचें।|संभाव्य कमी साखर: आत्ता 15 g साखर (3 चमचे किंवा एक ग्लास रस) घ्या आणि साखर तपासा.'),
        o('Recent loose motions, vomiting or heavy sweating|हाल में दस्त, उल्टी या बहुत पसीना|अलीकडे जुलाब, उलटी किंवा खूप घाम', h= {'mild_dehyd': 3, 'orthostatic': 1}),
        o('Pale, tired, heavy periods|पीलापन, थकान, ज़्यादा माहवारी|फिकटपणा, थकवा, जास्त मासिक पाळी', lv= 1, h= {'anaemia': 4},
            r= 'A haemoglobin test can check for anaemia.|हीमोग्लोबिन जाँच से एनीमिया का पता चलेगा।|हिमोग्लोबिन तपासणीने पांडुरोग कळेल.'),
        o('Started a new blood pressure medicine|BP की नई दवा शुरू की|रक्तदाबाचे नवीन औषध सुरू केले', lv= 1, h= {'orthostatic': 3},
            r= 'Tell your doctor - your medicine dose may need review.|डॉक्टर को बताएँ - दवा की खुराक बदलनी पड़ सकती है।|डॉक्टरांना सांगा - औषधाचा डोस बदलावा लागू शकतो.'),
        noneOpt(),
      ], multi= True),
      durationQ([
        o('Just today|सिर्फ़ आज|फक्त आज'),
        o('A few days|कुछ दिन|काही दिवस'),
        o('Comes and goes for weeks|हफ़्तों से आता-जाता|आठवड्यांपासून येते-जाते', lv= 1,
            r= 'Recurring dizziness should be assessed by a doctor.|बार-बार चक्कर की डॉक्टर से जाँच।|वारंवार चक्कराची डॉक्टरांकडून तपासणी.'),
      ]),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Sit or lie down straight away when dizzy to avoid falling.|चक्कर आते ही बैठ या लेट जाएँ ताकि गिरें नहीं।|चक्कर आल्यावर लगेच बसा किंवा झोपा, म्हणजे पडणार नाही.',
      'Get up slowly - sit on the bed edge for a minute before standing.|धीरे-धीरे उठें - खड़े होने से पहले एक मिनट बिस्तर के किनारे बैठें।|हळू उठा - उभे राहण्यापूर्वी एक मिनिट पलंगाच्या कडेला बसा.',
      'Drink water regularly and do not skip meals.|नियमित पानी पिएँ और भोजन न छोड़ें।|नियमित पाणी प्या आणि जेवण चुकवू नका.',
      'If you have diabetes, check your blood sugar when dizzy.|डायबिटीज़ हो तो चक्कर आने पर शुगर जाँचें।|मधुमेह असल्यास चक्कर आल्यावर साखर तपासा.',
    ],
    avoid= [
      'Do not drive, climb ladders or operate machinery while dizzy.|चक्कर में गाड़ी न चलाएँ, सीढ़ी न चढ़ें, मशीन न चलाएँ।|चक्कर असताना वाहन चालवू नका, शिडी चढू नका, यंत्र चालवू नका.',
      'Avoid alcohol and sudden head movements.|शराब और सिर की अचानक हरकत से बचें।|मद्य आणि डोक्याच्या अचानक हालचाली टाळा.',
    ],
    warning= [
      'Face droop, arm weakness or speech difficulty|चेहरा टेढ़ा, हाथ कमज़ोर या बोलने में दिक्कत|चेहरा वाकडा, हात कमजोर किंवा बोलण्यास त्रास',
      'Chest pain, palpitations or fainting|छाती दर्द, तेज़ धड़कन या बेहोशी|छातीत दुखणे, धडधड किंवा बेशुद्धी',
      'Sudden severe headache or double vision|अचानक तेज़ सिरदर्द या दोहरा दिखना|अचानक तीव्र डोकेदुखी किंवा दुहेरी दिसणे',
    ],
    consult=
        'See a doctor if dizziness keeps returning, you have fainted, or it comes with hearing loss or new medicines.|चक्कर बार-बार आए, बेहोश हुए हों, या कम सुनाई या नई दवा के साथ हो तो डॉक्टर को दिखाएँ।|चक्कर वारंवार येत असल्यास, बेशुद्ध झाल्यास किंवा कमी ऐकू येणे/नवीन औषधासह असल्यास डॉक्टरांना दाखवा.',
  ),

  # 14 ------------------------------------------------------------- FATIGUE
  Module(
    id= 'fatigue',
    icon= 'battery_2_bar_outlined',
    name= 'Fatigue and weakness|थकान और कमज़ोरी|थकवा आणि अशक्तपणा',
    desc= 'Feeling tired or low on energy|थका हुआ या कम ऊर्जा महसूस करना|थकलेले किंवा कमी ऊर्जा वाटणे',
    defaultExpl= 'lifestyle_fatigue',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Breathless at rest or chest pain|आराम में साँस फूलना या छाती दर्द|विश्रांतीत धाप किंवा छातीत दुखणे', lv= 3, r= _callNow, h= {'heart_risk': 4}),
        o('Sudden weakness of one side of the body|शरीर के एक तरफ़ अचानक कमज़ोरी|शरीराच्या एका बाजूला अचानक अशक्तपणा', lv= 3, r= _callNow, h= {'stroke_risk': 6}),
        o('Fainting episodes|बेहोशी के दौरे|बेशुद्धीचे प्रसंग', lv= 2,
            r= 'Fainting needs prompt medical evaluation.|बेहोशी की जल्दी डॉक्टरी जाँच ज़रूरी।|बेशुद्धीची लवकर वैद्यकीय तपासणी आवश्यक.'),
        o('Black stools or vomiting blood|काला मल या खून की उल्टी|काळी शौच किंवा रक्ताची उलटी', lv= 3, r= _callNow, h= {'ulcer': 3, 'anaemia': 2}),
        noneOpt(),
      ], multi= True),
      durationQ([
        o('Less than 2 weeks|2 हफ़्ते से कम|2 आठवड्यांपेक्षा कमी', h= {'post_viral': 1, 'lifestyle_fatigue': 1}),
        o('2 to 4 weeks|2 से 4 हफ़्ते|2 ते 4 आठवडे', lv= 1,
            r= 'Tiredness lasting more than 2 weeks is worth a check-up.|2 हफ़्ते से ज़्यादा थकान - जाँच कराएँ।|2 आठवड्यांपेक्षा जास्त थकवा - तपासणी करा.'),
        o('More than a month|एक महीने से ज़्यादा|एका महिन्यापेक्षा जास्त', lv= 1, h= {'anaemia': 1, 'thyroid': 1},
            r= 'Tiredness lasting more than a month should be investigated with simple blood tests.|एक महीने से ज़्यादा थकान - सामान्य रक्त जाँच कराएँ।|महिन्यापेक्षा जास्त थकवा - साध्या रक्त तपासण्या करा.'),
      ]),
      Q('assoc', 'Do any of these apply?|क्या इनमें से कुछ लागू होता है?|यापैकी काही लागू होते का?', [
        o('Poor sleep, long working hours or stress|कम नींद, लंबे काम के घंटे या तनाव|कमी झोप, जास्त कामाचे तास किंवा ताण', h= {'lifestyle_fatigue': 4}),
        o('Pale skin, breathless on stairs, heavy periods|पीली त्वचा, सीढ़ी पर साँस फूलना, ज़्यादा माहवारी|फिकट त्वचा, जिन्यावर धाप, जास्त मासिक पाळी', lv= 1, h= {'anaemia': 5},
            r= 'A haemoglobin test can check for anaemia.|हीमोग्लोबिन जाँच से एनीमिया का पता चलेगा।|हिमोग्लोबिन तपासणीने पांडुरोग कळेल.'),
        o('Very thirsty and urinating often|बहुत प्यास और बार-बार पेशाब|खूप तहान आणि वारंवार लघवी', lv= 1, h= {'diabetes_sx': 5},
            r= 'These can be signs of high blood sugar - get a sugar test.|ये हाई शुगर के संकेत हो सकते हैं - शुगर जाँच कराएँ।|ही वाढलेल्या साखरेची लक्षणे असू शकतात - साखर तपासा.'),
        o('Weight gain, feeling cold, dry skin or hair loss|वज़न बढ़ना, ठंड लगना, रूखी त्वचा या बाल झड़ना|वजन वाढणे, थंडी वाजणे, कोरडी त्वचा किंवा केस गळणे', lv= 1, h= {'thyroid': 5},
            r= 'A thyroid (TSH) blood test can check this.|थायरॉइड (TSH) रक्त जाँच से पता चलेगा।|थायरॉइड (TSH) रक्त तपासणीने कळेल.'),
        o('Recent fever or viral illness|हाल में बुखार या वायरल बीमारी|अलीकडे ताप किंवा विषाणूजन्य आजार', h= {'post_viral': 4}),
        o('Feeling low or losing interest in things|उदासी या चीज़ों में रुचि कम होना|उदास वाटणे किंवा गोष्टींमधील रस कमी होणे', lv= 1, h= {'low_mood': 5},
            r= 'Low mood is common and treatable - talking to a doctor or counsellor helps.|उदासी आम है और इलाज संभव - डॉक्टर या काउंसलर से बात करें।|उदासीनता सामान्य व उपचारक्षम आहे - डॉक्टर किंवा समुपदेशकाशी बोला.'),
        o('Unexplained weight loss or night sweats|बिना कारण वज़न घटना या रात में पसीना|कारणाशिवाय वजन घटणे किंवा रात्री घाम', lv= 1, h= {'tb': 3},
            r= 'Weight loss or night sweats need medical evaluation.|वज़न घटना या रात में पसीना - जाँच ज़रूरी।|वजन घटणे किंवा रात्री घाम - तपासणी आवश्यक.'),
        noneOpt(),
      ], multi= True),
      severityQ(),
      riskQ(),
    ],
    selfCare= [
      'Aim for 7-8 hours of sleep at regular times.|नियमित समय पर 7-8 घंटे सोएँ।|नियमित वेळी 7-8 तास झोपा.',
      'Eat regular balanced meals with iron-rich foods (green leafy vegetables, dals, jaggery, eggs).|आयरन युक्त संतुलित भोजन नियमित लें (हरी पत्तेदार सब्ज़ियाँ, दालें, गुड़, अंडे)।|लोहयुक्त संतुलित आहार नियमित घ्या (हिरव्या पालेभाज्या, डाळी, गूळ, अंडी).',
      'Drink enough water and get some daily sunlight and light exercise.|पर्याप्त पानी पिएँ, रोज़ थोड़ी धूप और हल्का व्यायाम करें।|पुरेसे पाणी प्या, दररोज थोडे ऊन आणि हलका व्यायाम घ्या.',
      'Take short breaks during work and limit screen time before bed.|काम के बीच छोटे ब्रेक लें, सोने से पहले स्क्रीन कम करें।|कामात लहान विश्रांती घ्या, झोपण्यापूर्वी स्क्रीन कमी करा.',
    ],
    avoid= [
      'Avoid relying on energy drinks, excess caffeine or alcohol.|एनर्जी ड्रिंक, ज़्यादा कैफ़ीन या शराब पर निर्भर न रहें।|एनर्जी ड्रिंक, जास्त कॅफिन किंवा मद्यावर अवलंबून राहू नका.',
      'Avoid starting tonics or supplements without knowing the cause.|कारण जाने बिना टॉनिक या सप्लीमेंट शुरू न करें।|कारण न कळता टॉनिक किंवा पूरक सुरू करू नका.',
    ],
    warning= [
      'Breathlessness at rest or chest pain|आराम में साँस फूलना या छाती दर्द|विश्रांतीत धाप किंवा छातीत दुखणे',
      'Sudden one-sided weakness|अचानक एक तरफ़ कमज़ोरी|अचानक एका बाजूला अशक्तपणा',
      'Fainting, black stools or vomiting blood|बेहोशी, काला मल या खून की उल्टी|बेशुद्धी, काळी शौच किंवा रक्ताची उलटी',
    ],
    consult=
        'See a doctor if tiredness lasts more than 2-4 weeks, or comes with weight change, thirst, paleness or low mood.|थकान 2-4 हफ़्ते से ज़्यादा रहे, या वज़न बदलाव, प्यास, पीलापन या उदासी के साथ हो तो डॉक्टर को दिखाएँ।|थकवा 2-4 आठवड्यांपेक्षा जास्त राहिल्यास, किंवा वजनातील बदल, तहान, फिकटपणा किंवा उदासीनतेसह असल्यास डॉक्टरांना दाखवा.',
  ),

  # 15 ---------------------------------------------------------- DEHYDRATION
  Module(
    id= 'dehydration',
    icon= 'local_drink_outlined',
    name= 'Dehydration|पानी की कमी|निर्जलीकरण',
    desc= 'Thirst, dry mouth, dark urine|प्यास, सूखा मुँह, गहरा पेशाब|तहान, कोरडे तोंड, गडद लघवी',
    defaultExpl= 'mild_dehyd',
    questions= [
      Q('danger', 'First, do you have any of these warning signs?|पहले बताएँ, क्या इनमें से कोई खतरे का संकेत है?|आधी सांगा, यापैकी कोणते धोक्याचे लक्षण आहे का?', [
        o('Confused, very drowsy or fainting|भ्रम, बहुत सुस्ती या बेहोशी|गोंधळ, खूप गुंगी किंवा बेशुद्धी', lv= 3, r= _callNow, h= {'severe_dehyd': 5}),
        o('Hot, dry skin after heat exposure with confusion|गर्मी के बाद गर्म, सूखी त्वचा और भ्रम|उष्णतेनंतर गरम, कोरडी त्वचा आणि गोंधळ', lv= 3, r= _callNow, h= {'heat_stroke': 7}),
        o('Fast breathing or fast heartbeat at rest|आराम में तेज़ साँस या तेज़ धड़कन|विश्रांतीत जलद श्वास किंवा जलद हृदयगती', lv= 3, r= _callNow, h= {'severe_dehyd': 4}),
        o('No urine for 8 hours or more|8 घंटे या अधिक से पेशाब नहीं|8 तास किंवा अधिक लघवी नाही', lv= 2, r= _dehydR, h= {'severe_dehyd': 3}),
        noneOpt(),
      ], multi= True),
      Q('cause', 'What is the likely cause?|संभावित कारण क्या है?|संभाव्य कारण काय आहे?', [
        o('Loose motions or vomiting|दस्त या उल्टी|जुलाब किंवा उलटी', h= {'moderate_dehyd': 1}),
        o('Heat or sun exposure|गर्मी या धूप|उष्णता किंवा ऊन', h= {'heat_exhaustion': 3}),
        o('Heavy exercise or physical work|भारी व्यायाम या शारीरिक काम|जड व्यायाम किंवा शारीरिक काम', h= {'heat_exhaustion': 1, 'mild_dehyd': 1}),
        o('Not drinking enough|पर्याप्त पानी नहीं पिया|पुरेसे पाणी प्यायले नाही', h= {'mild_dehyd': 3}),
        o('Fever|बुखार|ताप', h= {'mild_dehyd': 1}),
      ]),
      Q('signs', 'Which signs do you have?|कौन-से लक्षण हैं?|कोणती लक्षणे आहेत?', [
        o('Thirst and dry mouth|प्यास और मुँह सूखना|तहान आणि तोंड कोरडे', h= {'mild_dehyd': 3}),
        o('Dark yellow urine, less often|गहरा पीला पेशाब, कम बार|गडद पिवळी लघवी, कमी वेळा', lv= 1, h= {'moderate_dehyd': 3},
            r= 'Dark, infrequent urine means you need more fluids now.|गहरा, कम पेशाब - अभी ज़्यादा तरल चाहिए।|गडद, कमी लघवी - आत्ता जास्त द्रव हवे.'),
        o('Dizzy when standing|खड़े होने पर चक्कर|उभे राहताना चक्कर', lv= 2, r= _dehydR, h= {'moderate_dehyd': 3}),
        o('Heavy sweating, cramps and weakness|बहुत पसीना, ऐंठन और कमज़ोरी|खूप घाम, पेटके आणि अशक्तपणा', lv= 1, h= {'heat_exhaustion': 4},
            r= 'Move to a cool place, rest and drink ORS.|ठंडी जगह जाएँ, आराम करें, ORS पिएँ।|थंड ठिकाणी जा, विश्रांती घ्या, ORS प्या.'),
        o('Sunken eyes or very dry skin|धँसी आँखें या बहुत सूखी त्वचा|खोल गेलेले डोळे किंवा खूप कोरडी त्वचा', lv= 2, r= _dehydR, h= {'severe_dehyd': 3}),
      ], multi= True),
      Q('fluids', 'Can you drink and keep fluids down?|क्या आप पी सकते हैं और तरल रुकता है?|तुम्ही पिऊ शकता आणि द्रव टिकते का?', [
        o('Yes|हाँ|होय'),
        o('No, vomiting everything|नहीं, सब उल्टी हो जाता है|नाही, सगळे उलटून पडते', lv= 2, h= {'severe_dehyd': 2},
            r= 'If you cannot keep fluids down you may need fluids through a drip.|तरल न रुकने पर ड्रिप की ज़रूरत हो सकती है।|द्रव न टिकल्यास सलाईनची गरज भासू शकते.'),
      ]),
      riskQ(),
    ],
    selfCare= [
      _ors,
      'Drink small amounts often rather than a lot at once.|एक साथ बहुत नहीं, थोड़ा-थोड़ा बार-बार पिएँ।|एकदम जास्त नव्हे, थोडे-थोडे वारंवार प्या.',
      'Rest in a cool, shaded place and loosen tight clothing.|ठंडी, छायादार जगह आराम करें, तंग कपड़े ढीले करें।|थंड, सावलीच्या ठिकाणी विश्रांती घ्या, घट्ट कपडे सैल करा.',
      'Coconut water, buttermilk with salt, lemon water and soups also help.|नारियल पानी, नमक वाली छाछ, नींबू पानी और सूप भी मदद करते हैं।|नारळपाणी, मीठ घातलेले ताक, लिंबूपाणी आणि सूपही उपयोगी.',
      'Your urine should become light yellow when you are well hydrated.|पर्याप्त पानी होने पर पेशाब हल्का पीला हो जाना चाहिए।|पुरेसे पाणी झाल्यावर लघवी फिकट पिवळी व्हायला हवी.',
    ],
    avoid= [
      'Avoid alcohol, energy drinks and very sugary drinks.|शराब, एनर्जी ड्रिंक और बहुत मीठे पेय से बचें।|मद्य, एनर्जी ड्रिंक आणि खूप गोड पेये टाळा.',
      'Avoid strenuous activity in the hottest part of the day.|दिन की सबसे तेज़ गर्मी में भारी काम से बचें।|दिवसाच्या सर्वात उष्ण वेळी जड काम टाळा.',
    ],
    warning= [
      'Confusion, fainting or extreme drowsiness|भ्रम, बेहोशी या बहुत ज़्यादा सुस्ती|गोंधळ, बेशुद्धी किंवा अतिशय गुंगी',
      'No urine for 8 hours|8 घंटे पेशाब नहीं|8 तास लघवी नाही',
      'Hot, dry skin after heat exposure|गर्मी के बाद गर्म, सूखी त्वचा|उष्णतेनंतर गरम, कोरडी त्वचा',
      'Unable to keep fluids down|तरल न रुकना|द्रव न टिकणे',
    ],
    consult=
        'See a doctor today if you feel dizzy on standing, pass very little urine, or cannot keep fluids down.|खड़े होने पर चक्कर, बहुत कम पेशाब, या तरल न रुके तो आज ही डॉक्टर को दिखाएँ।|उभे राहताना चक्कर, खूप कमी लघवी किंवा द्रव न टिकल्यास आजच डॉक्टरांना दाखवा.',
  ),
]


