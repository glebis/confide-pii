"""Independent spelling candidates from the two pinned Mimesis male fields."""
import json
import re
from zipfile import ZipFile

from .inputs import canonical
from .names import clean


def derive(w, lang):
    # Conservative productive candidates only. Irregulars and vowel-final stems are skipped.
    if not re.fullmatch("[а-яіїєґ]{3,}", w):
        return ()
    if lang == "ru":
        if w.endswith(("й", "ь")):
            return (w[:-1] + "евич", w[:-1] + "евна")
        if w[-1] in "жчшщц":
            return (w + "евич", w + "евна")
        if w[-1] in "бвгдзклмнпрстфх":
            return (w + "ович", w + "овна")
    if lang == "uk":
        if w.endswith("й"):
            return (w + "ович", w[:-1] + "ївна")
        if w.endswith("ь"):
            return (w[:-1] + "ьович", w[:-1] + "івна")
        if w[-1] in "бвгґджзклмнпрстфхцчшщ":
            return (w + "ович", w + "івна")
    return ()


def candidates(wheel):
    forms = set()
    with ZipFile(wheel) as z:
        for lang in ("ru", "uk"):
            source = json.loads(z.read(f"mimesis/datasets/{lang}/person.json"))
            for word in source["names"]["male"]:
                forms.update(derive(clean(word), lang))
    return canonical(sorted(forms))
