"""A small, dependency-free PDF writer (A4, Helvetica, colour boxes, QR codes).
Standard PDF fonts cover Latin-1 only, so other characters are replaced."""
import zlib

_W = {
    'F1': [278, 278, 355, 556, 556, 889, 667, 191, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 278, 278, 584, 584, 584, 556, 1015, 667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 278, 278, 278, 469, 556, 333, 556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833, 556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500, 334, 260, 334, 584, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 278, 333, 556, 556, 556, 556, 260, 556, 333, 737, 370, 556, 584, 333, 737, 333, 400, 584, 333, 333, 333, 556, 537, 278, 333, 333, 365, 556, 834, 834, 834, 611, 667, 667, 667, 667, 667, 667, 1000, 722, 667, 667, 667, 667, 278, 278, 278, 278, 722, 722, 778, 778, 778, 778, 778, 584, 778, 722, 722, 722, 722, 667, 667, 611, 556, 556, 556, 556, 556, 556, 889, 500, 556, 556, 556, 556, 278, 278, 278, 278, 556, 556, 556, 556, 556, 556, 556, 584, 611, 556, 556, 556, 556, 500, 556, 500],
    'F2': [278, 333, 474, 556, 556, 889, 722, 238, 333, 333, 389, 584, 278, 333, 278, 278, 556, 556, 556, 556, 556, 556, 556, 556, 556, 556, 333, 333, 584, 584, 584, 611, 975, 722, 722, 722, 722, 667, 611, 778, 722, 278, 556, 722, 611, 833, 722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611, 333, 278, 333, 584, 556, 333, 556, 611, 556, 611, 556, 333, 611, 611, 278, 278, 556, 278, 889, 611, 611, 611, 611, 389, 556, 333, 611, 556, 778, 556, 556, 500, 389, 280, 389, 584, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 761, 278, 333, 556, 556, 556, 556, 280, 556, 333, 737, 370, 556, 584, 333, 737, 333, 400, 584, 333, 333, 333, 611, 556, 278, 333, 333, 365, 556, 834, 834, 834, 611, 722, 722, 722, 722, 722, 722, 1000, 722, 667, 667, 667, 667, 278, 278, 278, 278, 722, 722, 778, 778, 778, 778, 778, 584, 778, 722, 722, 722, 722, 667, 667, 611, 556, 556, 556, 556, 556, 556, 889, 556, 556, 556, 556, 556, 278, 278, 278, 278, 611, 611, 611, 611, 611, 611, 611, 584, 611, 611, 611, 611, 611, 556, 611, 556],
}

PAGE_W, PAGE_H = 595.28, 841.89


def latin(text):
    out = []
    for ch in str(text if text is not None else ''):
        o = ord(ch)
        if ch in '\u2013\u2014\u2022':
            out.append('-')
        elif ch in '\u2018\u2019':
            out.append("'")
        elif ch in '\u201c\u201d':
            out.append('"')
        elif o == 9:
            out.append(' ')
        elif 32 <= o < 127 or 160 <= o < 256:
            out.append(ch)
        elif o in (10, 13):
            out.append(' ')
        else:
            out.append('?')
    return ''.join(out)


def width(text, size, font='F1'):
    table = _W[font]
    return sum(table[ord(c) - 32] if 32 <= ord(c) < 256 else 500 for c in text) * size / 1000.0


def _esc(s):
    return s.replace('\\', '\\\\').replace('(', '\\(').replace(')', '\\)')


def wrap(text, size, max_w, font='F1'):
    words = latin(text).split(' ')
    lines, cur = [], ''
    for wd in words:
        trial = wd if not cur else cur + ' ' + wd
        if width(trial, size, font) <= max_w:
            cur = trial
            continue
        if cur:
            lines.append(cur)
        while width(wd, size, font) > max_w and len(wd) > 1:  # very long word
            cut = len(wd)
            while cut > 1 and width(wd[:cut], size, font) > max_w:
                cut -= 1
            lines.append(wd[:cut])
            wd = wd[cut:]
        cur = wd
    if cur or not lines:
        lines.append(cur)
    return lines


def rgb(hex_color):
    h = hex_color.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


class Pdf:
    def __init__(self, title='Triora'):
        self.title = latin(title)
        self.pages = []
        self.ops = None
        self.margin = 40
        self.y = 0
        self.new_page()

    # ---- low level
    def new_page(self):
        self.ops = []
        self.pages.append(self.ops)
        self.y = PAGE_H - self.margin

    def rect(self, x, y, w, h, fill):
        r, g, b = rgb(fill)
        self.ops.append(f'{r:.3f} {g:.3f} {b:.3f} rg {x:.2f} {y:.2f} {w:.2f} {h:.2f} re f')

    def text(self, x, y, s, size=10, bold=False, color='#023047'):
        r, g, b = rgb(color)
        font = 'F2' if bold else 'F1'
        self.ops.append(f'BT {r:.3f} {g:.3f} {b:.3f} rg /{font} {size} Tf {x:.2f} {y:.2f} Td ({_esc(latin(s))}) Tj ET')

    def ensure(self, h):
        if self.y - h < self.margin:
            self.new_page()

    @property
    def content_w(self):
        return PAGE_W - 2 * self.margin

    # ---- layout helpers
    def paragraph(self, s, size=10, bold=False, color='#023047', indent=0, gap=3):
        lh = size * 1.35
        for line in wrap(s, size, self.content_w - indent, 'F2' if bold else 'F1'):
            self.ensure(lh)
            self.y -= lh
            self.text(self.margin + indent, self.y + size * 0.25, line, size, bold, color)
        self.y -= gap

    def bullet(self, s, size=10):
        lh = size * 1.35
        lines = wrap(s, size, self.content_w - 14)
        for i, line in enumerate(lines):
            self.ensure(lh)
            self.y -= lh
            if i == 0:
                self.text(self.margin + 2, self.y + size * 0.25, '-', size)
            self.text(self.margin + 14, self.y + size * 0.25, line, size)
        self.y -= 2

    def box(self, s, fill, fg='#023047', size=12, bold=True, pad=8):
        lines = wrap(s, size, self.content_w - 2 * pad, 'F2' if bold else 'F1')
        h = len(lines) * size * 1.35 + 2 * pad
        self.ensure(h)
        self.rect(self.margin, self.y - h, self.content_w, h, fill)
        yy = self.y - pad
        for line in lines:
            yy -= size * 1.35
            self.text(self.margin + pad, yy + size * 0.3, line, size, bold, fg)
        self.y -= h + 8

    def header(self, title, subtitle):
        h = 58
        self.rect(self.margin, self.y - h, self.content_w, h, '#00796B')
        self.text(self.margin + 14, self.y - 26, 'TRIORA', 20, True, '#FFFFFF')
        self.text(self.margin + 14, self.y - 42, 'Offline Clinical Support', 9, False, '#FFFFFF')
        tw = width(latin(title), 13, 'F2')
        self.text(self.margin + self.content_w - 14 - tw, self.y - 26, title, 13, True, '#FFFFFF')
        sw = width(latin(subtitle), 9)
        self.text(self.margin + self.content_w - 14 - sw, self.y - 42, subtitle, 9, False, '#FFFFFF')
        self.y -= h + 14

    def key_values(self, rows):
        for k, v in rows:
            lines = wrap(v if v not in (None, '') else '-', 10, self.content_w - 130, 'F2')
            for i, line in enumerate(lines):
                self.ensure(14)
                self.y -= 14
                if i == 0:
                    self.text(self.margin, self.y + 3, k, 9.5, False, '#555555')
                self.text(self.margin + 130, self.y + 3, line, 10, True)
        self.y -= 8

    def section(self, title, items):
        self.ensure(40)
        self.y -= 6
        self.paragraph(title, 12, True, '#00796B', gap=2)
        if not items:
            self.bullet('-')
        for it in items:
            self.bullet(it)

    def qr(self, matrix, x, y, size):
        n = len(matrix)
        cell = size / n
        for r, row in enumerate(matrix):
            for c, on in enumerate(row):
                if on:
                    self.rect(x + c * cell, y + size - (r + 1) * cell, cell + 0.05, cell + 0.05, '#000000')

    # ---- output
    def save(self, path):
        objs = []

        def add(body):
            objs.append(body)
            return len(objs)

        f1 = add(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>')
        f2 = add(b'<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>')
        pages_id = len(objs) + 1
        objs.append(None)  # placeholder for Pages
        kids = []
        for ops in self.pages:
            data = zlib.compress('\n'.join(ops).encode('latin-1'))
            cid = add(b'<< /Length %d /Filter /FlateDecode >>\nstream\n' % len(data) + data + b'\nendstream')
            pid = add(('<< /Type /Page /Parent %d 0 R /MediaBox [0 0 %.2f %.2f] /Contents %d 0 R '
                       '/Resources << /Font << /F1 %d 0 R /F2 %d 0 R >> >> >>' % (pages_id, PAGE_W, PAGE_H, cid, f1, f2)).encode())
            kids.append(pid)
        objs[pages_id - 1] = ('<< /Type /Pages /Kids [%s] /Count %d >>' % (' '.join('%d 0 R' % k for k in kids), len(kids))).encode()
        info = add(('<< /Title (%s) /Producer (Triora) >>' % _esc(self.title)).encode('latin-1'))
        catalog = add(('<< /Type /Catalog /Pages %d 0 R >>' % pages_id).encode())
        out = bytearray(b'%PDF-1.4\n%\xe2\xe3\xcf\xd3\n')
        offsets = []
        for i, body in enumerate(objs, 1):
            offsets.append(len(out))
            out += b'%d 0 obj\n' % i + body + b'\nendobj\n'
        xref = len(out)
        out += b'xref\n0 %d\n0000000000 65535 f \n' % (len(objs) + 1)
        for off in offsets:
            out += b'%010d 00000 n \n' % off
        out += (b'trailer\n<< /Size %d /Root %d 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF\n'
                % (len(objs) + 1, catalog, info, xref))
        with open(path, 'wb') as fh:
            fh.write(bytes(out))
