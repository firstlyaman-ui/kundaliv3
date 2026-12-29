"""A cycle's envelope can have pauses; ensure report translations make that explicit."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kundali.classic.i18n import translate as classic_translate
from kundali.i18n import translate as report_translate

ordinals = ['प्रथम', 'द्वितीय', 'तृतीय', 'चतुर्थ', 'पंचम', 'षष्ठ', 'सप्तम', 'अष्टम']

def test_sade_sati_cycle_window_labels():
    for translate in (classic_translate, report_translate):
        for number, ordinal in enumerate(ordinals, 1):
            hindi = f'{ordinal} चक्र की समय-सीमा (बीच में विराम संभव)'
            english = f'Sade Sati cycle {number} window (pauses possible)'
            sample = f'<b>{hindi}</b>'
            assert translate(sample, 'en') == f'<b>{english}</b>'
            assert translate(sample, 'hi') == sample
            both = translate(sample, 'bi')
            assert hindi in both and english in both

if __name__ == '__main__':
    test_sade_sati_cycle_window_labels()
    print('PASS: 8 cycle labels, English/Hindi/bilingual, both translation modules')
