"""Static regression guard for the product refinement; real browser QA is separate."""
from pathlib import Path
import re
web=Path(__file__).resolve().parents[1]/'web'
home=(web/'index.html').read_text()
tools=(web/'tools.html').read_text()
assert 'id="sheet" inert aria-hidden="true"' in home
assert 'id="pay" inert aria-hidden="true"' in home
assert 'id="pdf" aria-label="Download or print PDF"' in home
assert 'function syncModals()' in home and 'function wrapFocus' in home
assert 'aria-activedescendant' in home and 'aria-activedescendant' in tools
assert 'function fieldError' in home
assert 'for good' not in home.lower()
assert 'all three languages' not in home.lower()
assert all(('data-v="'+v+'"') in home and ('data-pr="'+v+'"') in home for v in ('v6','v8'))
assert 'data-pr="v7"' not in home
assert all(('data-v="'+v+'"') in home for v in ('en','hi','hl','bi'))
assert 'function invalidateChart' in tools and 'function invalidatePan' in tools
assert 'if(rev!==chartRev||request!==askRev||!m.isConnected)return' in tools
assert "if(!$('pplace')._pl)" in tools
assert "if(!b||rev!==chartRev||!FACTS)return" in tools
assert "b.onclick=()=>{if(!FACTS)" in tools
assert '/api/report' in home and '/api/facts' in tools
print('PASS: static report identifiers, modalities, labels, geocoder and stale-state safeguards')
