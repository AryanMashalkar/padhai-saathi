"""All subjects: chapter lists (toc.py) plus own-words lessons and questions from subjects/*.txt.
Block format:  @6s 1 | Hindi title
  M point ~ point        (Marathi lesson)
  H point ~ point        (Hindi lesson)
  Q question|right|wrong|wrong     (Marathi)
  q question|right|wrong|wrong     (the same question in Hindi)
Language books (m, e, h) have their own language only: use M and Q."""
import glob, re
from pathlib import Path
from toc import T

SPECIAL = {'3v':('परिसर अभ्यास: निसर्ग','पर्यावरण अध्ययन: प्रकृति'),'3w':('परिसर अभ्यास: समाज','पर्यावरण अध्ययन: समाज'),
 '4w':('परिसर अभ्यास १','पर्यावरण अध्ययन १'),'4x':('इतिहास: शिवछत्रपती','इतिहास: शिवछत्रपति'),
 '5v':('परिसर अभ्यास १','पर्यावरण अध्ययन १'),'5w':('परिसर अभ्यास २ (इतिहास)','पर्यावरण अध्ययन २ (इतिहास)')}
NAMES = {'m':('मराठी','मराठी'),'e':('English','English'),'h':('हिंदी','हिंदी'),'s':('सामान्य विज्ञान','सामान्य विज्ञान'),'c':('इतिहास','इतिहास'),'g':('भूगोल','भूगोल')}
ORDER = 'vwxscgmhe'

def content():
    out = {}
    for f in sorted(glob.glob(str(Path(__file__).parent / 'subjects' / '*.txt'))):
        cur = None
        for n, line in enumerate(Path(f).read_text(encoding='utf-8').splitlines(), 1):
            line = line.strip()
            if not line: continue
            if line[0] == '@':
                head, _, hi = line[1:].partition('|')
                k, no = head.split()
                assert (k, int(no)) not in out and (1 <= int(no) <= len(T[k]) or (int(no) == 0 and k[1] in 'meh')), (f, n, line)
                cur = out[k, int(no)] = {'hi': hi.strip(), 'M': [], 'H': [], 'Q': [], 'q': []}
                continue
            tag, body = line[0], line[2:]
            if tag in 'MH': cur[tag] = [x.strip() for x in body.split('~')]
            elif tag in 'Qq':
                parts = [x.strip() for x in body.split('|')]
                assert len(parts) >= 3 and len(set(parts[1:])) == len(parts) - 1, (f, n, line)
                cur[tag].append(parts)
            else: raise AssertionError((f, n, line))
    for key, c in out.items():
        assert c['M'] and len(c['Q']) >= 3, key
        if key[0][1] not in 'meh':
            assert c['hi'] and len(c['H']) == len(c['M']), key
            assert [len(x) for x in c['Q']] == [len(x) for x in c['q']], key
    return out

def build():
    C = content()
    data = {'mr': {}, 'hi': {}}
    for lang, i in (('mr', 0), ('hi', 1)):
        for std in range(3, 10):
            books = []
            gram = {'m': 'व्याकरण सराव', 'e': 'Grammar practice', 'h': 'व्याकरण अभ्यास'}
            for code in ORDER:
                k = f'{std}{code}'
                if k not in T: continue
                chs = []
                for no, title in [(0, gram.get(code))] * ((k, 0) in C) + list(enumerate(T[k], 1)):
                    c = C.get((k, no))
                    ch = {'no': no, 'name': title}
                    if c:
                        hindi = lang == 'hi' and code not in 'meh'
                        if hindi: ch['name'] = c['hi']
                        hint = 'धड्यातील मुख्य मुद्दे आठव.' if lang == 'mr' else 'पाठ की मुख्य बातें याद करो।'
                        ch['points'] = c['H' if hindi else 'M']
                        ch['items'] = [{'q': p[0], 'a': p[1], 'o': p[1:], 'h': hint} for p in c['q' if hindi else 'Q']]
                    chs.append(ch)
                books.append({'code': code, 'name': SPECIAL.get(k, NAMES.get(code))[i], 'ch': chs})
            data[lang][std] = books
    return data, len(C), sum(len(c['Q']) for c in C.values())
