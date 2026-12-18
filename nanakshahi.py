"""Nanakshahi (2003, fixed solar) date maths. Year starts 14 March; epoch 1469 CE."""
import calendar
from datetime import date, timedelta

MONTHS = ["ਚੇਤ", "ਵੈਸਾਖ", "ਜੇਠ", "ਹਾੜ", "ਸਾਵਣ", "ਭਾਦੋਂ",
          "ਅੱਸੂ", "ਕੱਤਕ", "ਮੱਘਰ", "ਪੋਹ", "ਮਾਘ", "ਫੱਗਣ"]
GMONTHS = ["ਜਨਵਰੀ", "ਫ਼ਰਵਰੀ", "ਮਾਰਚ", "ਅਪ੍ਰੈਲ", "ਮਈ", "ਜੂਨ",
           "ਜੁਲਾਈ", "ਅਗਸਤ", "ਸਤੰਬਰ", "ਅਕਤੂਬਰ", "ਨਵੰਬਰ", "ਦਸੰਬਰ"]
WSHORT = ["ਐਤ", "ਸੋਮ", "ਮੰਗਲ", "ਬੁੱਧ", "ਵੀਰ", "ਸ਼ੁੱਕ", "ਸ਼ਨਿੱ"]  # Sunday first
WFULL = ["ਸੋਮਵਾਰ", "ਮੰਗਲਵਾਰ", "ਬੁੱਧਵਾਰ", "ਵੀਰਵਾਰ", "ਸ਼ੁੱਕਰਵਾਰ", "ਸ਼ਨਿੱਚਰਵਾਰ", "ਐਤਵਾਰ"]  # Monday first

# (month index, day): (Gurmukhi title, English line). Fixed dates of the 2003 calendar.
EVENTS = {
    (0, 1): ("ਨਾਨਕਸ਼ਾਹੀ ਨਵਾਂ ਸਾਲ", "Nanakshahi New Year"),
    (1, 1): ("ਵਿਸਾਖੀ", "Vaisakhi: the Khalsa was created at Anandpur Sahib, 1699"),
    (5, 17): ("ਗੁਰੂ ਗ੍ਰੰਥ ਸਾਹਿਬ ਦਾ ਪਹਿਲਾ ਪ੍ਰਕਾਸ਼", "First Parkash of Guru Granth Sahib Ji, Delhi, 1604"),
    (8, 11): ("ਸ਼ਹੀਦੀ ਗੁਰੂ ਤੇਗ ਬਹਾਦਰ ਜੀ", "Martyrdom of Guru Tegh Bahadur Ji, Delhi, 1675"),
    (9, 8): ("ਸ਼ਹੀਦੀ ਵੱਡੇ ਸਾਹਿਬਜ਼ਾਦੇ", "Elder Sahibzade martyred at Chamkaur Sahib, 1704"),
    (9, 13): ("ਸ਼ਹੀਦੀ ਛੋਟੇ ਸਾਹਿਬਜ਼ਾਦੇ", "Younger Sahibzade martyred at Sirhind, 1704"),
    (9, 23): ("ਪ੍ਰਕਾਸ਼ ਪੁਰਬ ਗੁਰੂ ਗੋਬਿੰਦ ਸਿੰਘ ਜੀ", "Parkash Purab of Guru Gobind Singh Ji, Patna, 1666"),
    (10, 1): ("ਮਾਘੀ", "Maghi: the Forty Muktas, Muktsar, 1705"),
}


def pn(n):
    """Western number -> Gurmukhi numerals."""
    return "".join("੦੧੨੩੪੫੬੭੮੯"[int(c)] for c in str(n))
    
    
def to_ns(d):
    """Gregorian date -> (nanakshahi year, month index 0-11, day 1-31)."""
    y = d.year if d >= date(d.year, 3, 14) else d.year - 1
    off = (d - date(y, 3, 14)).days
    lens = [31] * 5 + [30] * 6 + [31 if calendar.isleap(y + 1) else 30]
    for m, n in enumerate(lens):
        if off < n:
            return y - 1468, m, off + 1
        off -= n
        
        
def event_on(d):
    _, m, n = to_ns(d)
    return EVENTS.get((m, n))
    
    
def next_event(d):
    """First event strictly after d -> (date, event)."""
    for i in range(1, 367):
        x = d + timedelta(days=i)
        e = event_on(x)
        if e:
            return x, e
