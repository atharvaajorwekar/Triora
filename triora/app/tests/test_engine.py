"""Quick checks for the Triora Python engine. Run: python -m unittest discover -s app/tests -v"""
import os
import sys
import tempfile
import unittest

os.environ['TRIORA_DATA_DIR'] = tempfile.mkdtemp()
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from triora import adult, api, documents, imci  # noqa: E402


class EngineTests(unittest.TestCase):
    def test_content_loads(self):
        c = adult.content_json()
        self.assertEqual(len(c['modules']), 15)
        self.assertGreaterEqual(len(c['symptoms']), 40)

    def test_emergency_sign_is_emergency(self):
        r = adult.evaluate('fever', [], {'danger': [0]})
        self.assertEqual(r['level'], 3)

    def test_home_care_case(self):
        r = adult.evaluate('cough', [], {'danger': [4], 'duration': [0], 'type': [0], 'severity': [0], 'risk': [5]})
        self.assertEqual(r['level'], 0)

    def test_child_pneumonia_dose(self):
        r = imci.assess_child({'ageMonths': 18, 'weightKg': 10, 'cough': True, 'respRate': 48})
        self.assertEqual(r['items'][0]['name'][0], 'Pneumonia')
        self.assertIn('375 mg', r['items'][0]['treatment'][0][0])

    def test_child_danger_sign_refers(self):
        r = imci.assess_child({'ageMonths': 10, 'lethargic': True})
        self.assertEqual(r['urgency'], 3)

    def test_negation_and_labs(self):
        a = documents.analyse('No fever. Cough for 2 weeks.\nHemoglobin 10.2 g/dL 12-15')
        self.assertIn('fever', [x['id'] for x in a['negatives']])
        self.assertIn('cough', [x['id'] for x in a['positives']])
        self.assertEqual(a['labs'][0]['flag'], 'L')

    def test_pin_and_report_flow(self):
        created = api.handle('/auth/create', {'name': 'Report Tester', 'pin': '2468'})
        self.assertTrue(api.handle('/auth/check', {'pin': '2468'})['ok'])
        uid = created['userId']
        self.assertTrue(api.handle('/auth/checkRecovery', {'userId': uid, 'code': created['recovery']})['ok'])
        aid = api.handle('/adult/save', {'module': 'headache', 'answers': {'danger': [5]}})['id']
        rep = api.handle('/reports/assessment', {'assessmentId': aid})
        self.assertTrue(os.path.exists(rep['path']))
        self.assertEqual(api.handle('/reports/verify', {'text': rep['id']})['status'], 'valid')


    def test_users_see_only_their_own_records(self):
        a = api.handle('/auth/create', {'name': 'Asha', 'pin': '1111'})['userId']
        api.handle('/db/insert', {'table': 'medicines', 'row': {'name': 'Asha-med', 'times': '08:00', 'created': 'x'}})
        api.handle('/adult/save', {'module': 'fever', 'answers': {'danger': [6]}})
        doc_a = api.handle('/db/insert', {'table': 'vitals', 'row': {'kind': 'Weight', 'value': '60', 'recorded': 'x'}})['id']
        api.handle('/auth/logout')
        with self.assertRaises(Exception):
            api.handle('/db/query', {'table': 'medicines'})  # nobody signed in -> no data at all
        self.assertEqual(api.handle('/reminders/plan')['items'], [])

        b = api.handle('/auth/create', {'name': 'Bala', 'pin': '2222'})['userId']
        self.assertNotEqual(a, b)
        self.assertEqual(api.handle('/db/query', {'table': 'medicines'})['rows'], [])
        self.assertEqual(api.handle('/db/count', {'table': 'assessments'})['n'], 0)
        self.assertIsNone(api.handle('/db/byId', {'table': 'vitals', 'id': doc_a})['row'])
        self.assertEqual(api.handle('/db/delete', {'table': 'vitals', 'id': doc_a})['n'], 0)  # cannot touch Asha's data
        api.handle('/db/insert', {'table': 'medicines', 'row': {'name': 'Bala-med', 'created': 'x'}})
        api.handle('/auth/logout')

        self.assertFalse(api.handle('/auth/login', {'userId': a, 'pin': '2222'})['ok'])  # Bala's PIN fails for Asha
        self.assertTrue(api.handle('/auth/login', {'userId': a, 'pin': '1111'})['ok'])
        names = [m['name'] for m in api.handle('/db/query', {'table': 'medicines'})['rows']]
        self.assertEqual(names, ['Asha-med'])
        self.assertEqual(api.handle('/db/count', {'table': 'vitals'})['n'], 1)

        api.handle('/account/delete')  # deleting Asha leaves Bala intact
        self.assertNotIn(a, [u['id'] for u in api.handle('/auth/state')['users']])
        self.assertTrue(api.handle('/auth/login', {'userId': b, 'pin': '2222'})['ok'])
        self.assertEqual([m['name'] for m in api.handle('/db/query', {'table': 'medicines'})['rows']], ['Bala-med'])



class DocumentReadingTests(unittest.TestCase):
    """Report upload: text repair, scanned-PDF detection, OCR row order and lab parsing."""

    def test_symbol_font_text_is_repaired(self):
        from triora import documents
        garbled = ''.join(chr(0xF000 + ord(c)) for c in 'Hemoglobin 10.4 g/dL 12-15')
        self.assertEqual(documents.clean_text(garbled), 'Hemoglobin 10.4 g/dL 12-15')

    def test_unreadable_text_asks_for_ocr(self):
        from triora import documents
        self.assertTrue(documents.needs_ocr('\u0001\u0002  ' * 40))
        self.assertTrue(documents.needs_ocr(''))
        self.assertFalse(documents.needs_ocr(
            'Patient name and age. Hemoglobin test result is low. Reference range for the blood sample is normal.'))

    def test_scanned_pdf_and_locked_pdf(self):
        import tempfile, os
        from PIL import Image
        from pypdf import PdfWriter
        from triora import documents
        d = tempfile.mkdtemp()
        scan = os.path.join(d, 'scan.pdf')
        Image.new('RGB', (600, 800), 'white').save(scan)
        r = documents.extract(scan)
        self.assertTrue(r['needsOcr'])
        self.assertEqual(r['text'], '')
        locked = os.path.join(d, 'locked.pdf')
        w = PdfWriter(clone_from=scan)
        w.encrypt(user_password='secret', algorithm='RC4-128')
        w.write(locked)
        r = documents.extract(locked)
        self.assertTrue(r['locked'])
        self.assertFalse(r['needsOcr'])

    def test_ocr_lines_are_put_back_in_rows(self):
        from triora import documents
        lines = [
            {'page': 1, 'text': '10.4', 'left': 500, 'right': 560, 'top': 102, 'bottom': 130},
            {'page': 1, 'text': 'Hemoglobin', 'left': 50, 'right': 200, 'top': 100, 'bottom': 128},
            {'page': 1, 'text': '12.0 - 15.0', 'left': 800, 'right': 900, 'top': 99, 'bottom': 127},
            {'page': 1, 'text': 'g/dL', 'left': 650, 'right': 700, 'top': 101, 'bottom': 129},
            {'page': 1, 'text': 'Platelet Count', 'left': 50, 'right': 220, 'top': 150, 'bottom': 178},
            {'page': 1, 'text': '2.1 lakh/cumm 1.5 - 4.5', 'left': 500, 'right': 900, 'top': 151, 'bottom': 179},
        ]
        text = documents.ocr_text(lines)
        self.assertEqual(text.splitlines()[:2], ['Hemoglobin 10.4 g/dL 12.0 - 15.0', 'Platelet Count 2.1 lakh/cumm 1.5 - 4.5'])
        labs = {l['name']: l['flag'] for l in documents.analyse(text)['labs']}
        self.assertEqual(labs, {'Hemoglobin': 'L', 'Platelet Count': 'N'})

    def test_common_lab_report_formats(self):
        from triora.lab import explain, parse_lab_values
        text = '\n'.join([
            'Total WBC Count   11,800  cells/cumm  4000 - 11000',
            'Glucose Fasting (FBS) 132 H mg/dl 70 - 110',
            'Total Cholesterol  245  mg/dL  < 200',
            'HDL Cholesterol 38 mg/dL > 40',
            'RBC Count 4.8 4.5 - 5.5 mill/cumm',
            'ESR 28 H mm/hr',
            'Age / Sex : 45 Years / Male',
        ])
        got = {v['name']: (v['value'], v['unit'], v['flag']) for v in explain(parse_lab_values(text))}
        self.assertEqual(got, {
            'Total WBC Count': ('11800', 'cells/cumm', 'H'),
            'Glucose Fasting (FBS)': ('132', 'mg/dl', 'H'),
            'Total Cholesterol': ('245', 'mg/dL', 'H'),
            'HDL Cholesterol': ('38', 'mg/dL', 'L'),
            'RBC Count': ('4.8', 'mill/cumm', 'N'),
            'ESR': ('28', 'mm/hr', 'H'),
        })


class SimpleReportTests(unittest.TestCase):
    """Uploaded reports are explained in simple words."""

    def summary(self, text):
        from triora import documents
        return documents.analyse(text)['summary']

    def test_hba1c_without_range_is_explained(self):
        s = self.summary('Patient Name : Mr. Ramesh Patil   Age : 52 Years\nHbA1c % 4.00')
        t = s['tests'][0]
        self.assertEqual((t['flag'], t['rangeSource']), ('N', 'usual'))
        self.assertIn('healthy', t['meaning'][0])
        self.assertEqual(s['level'], 'ok')
        self.assertIn(['Name', 'नाम', 'नाव'], [d[0] for d in s['details']])

    def test_blood_test_in_plain_words(self):
        s = self.summary('Haemoglobin 10.4 g/dL 12.0 - 15.0\nPlatelet Count 2.1 lakh/cumm 1.5 - 4.5\n'
                         'Impression: Microcytic anaemia.')
        flags = {t['name']: (t['flag'], t['status'][0]) for t in s['tests']}
        self.assertEqual(flags['Haemoglobin'], ('L', 'A little low'))
        self.assertEqual(flags['Platelet Count'], ('N', 'Normal'))
        self.assertIn('anaemia', [w['term'] for w in s['words']])
        self.assertTrue(any('weak blood' in n['simple'] for n in s['notes']))
        self.assertEqual(s['level'], 'attention')

    def test_prescription_medicines(self):
        s = self.summary('Rx\n1. Tab Paracetamol 650 mg 1-0-1 x 5 days after food\n2. Cap Amoxicillin 500 mg BD')
        meds = {m['name']: m['how'][0] for m in s['medicines']}
        self.assertEqual(meds['Paracetamol 650 mg'], '1 in the morning, 1 at night, after food, for 5 days')
        self.assertEqual(meds['Amoxicillin 500 mg'], 'twice a day')
        self.assertEqual(s['tests'], [])          # medicine lines are not lab results

    def test_dangerous_reading_is_urgent(self):
        s = self.summary('O/E: SpO2 88%, BP 190/120 mmHg')
        self.assertEqual(s['level'], 'urgent')


if __name__ == '__main__':
    unittest.main()
