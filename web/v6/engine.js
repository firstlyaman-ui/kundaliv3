/* V6 simple report: free PREVIEW only (public). The full text is not in this file.
   It is served by the server (GET /api/v6/full.js?k=<ticket>) only after a paid V6 unlock,
   and then adds KV3G1.build(input, lang). */
(function (global) {
  'use strict';
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (ch) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[ch]));
  const time12 = (tob) => {
    const [h, m] = String(tob || '0:0').split(':').map(Number);
    return String(h % 12 || 12).padStart(2, '0') + ':' + String(m || 0).padStart(2, '0') + ' ' + (h >= 12 ? 'PM' : 'AM');
  };
  const dobPretty = (dob) => {
    const [y, m, d] = String(dob || '').split('-').map(Number);
    return new Date(y, m - 1, d).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
  };
  const TITLES = {
    en: ['Nature and core personality', 'Health, energy and daily routine', 'Study and learning style', 'Behaviour at home and with others',
         'Career, money and long-term future', 'Relationships and marriage', 'Home, property and travel', 'Inner values, strengths and obstacles',
         'Timeline: this chapter and the next 10 years', 'Practical everyday habits'],
    hi: ['स्वभाव और मूल व्यक्तित्व', 'सेहत, ऊर्जा और रोज़ की दिनचर्या', 'पढ़ाई और सीखने का तरीका', 'घर और दूसरों के साथ व्यवहार',
         'करियर, धन और आगे का भविष्य', 'रिश्ते और विवाह', 'घर, संपत्ति और यात्रा', 'भीतरी मूल्य, ताकत और रुकावटें',
         'समय-रेखा: यह दौर और अगले 10 वर्ष', 'रोज़ की व्यावहारिक आदतें'],
    hl: ['Swabhav aur core personality', 'Sehat, energy aur daily routine', 'Padhai aur seekhne ka tarika', 'Ghar aur logon ke saath vyavahar',
         'Career, paisa aur aage ka bhavishya', 'Rishte aur shaadi', 'Ghar, property aur yatra', 'Bheetari values, taqat aur rukawatein',
         'Timeline: abhi ka daur aur agle 10 saal', 'Roz ki practical aadatein']
  };
  const T = {
    en: { h: 'The full report is locked', sub: (n) => n + ' short sections in plain language, about 4 printed pages in each language (English, Hindi or Hinglish).', btn: (p) => 'Unlock full report · ₹' + p, note: 'For entertainment and informational purposes only. We cannot be held responsible in any way for decisions or outcomes. Buy and use at your own discretion.', lbl: ['Name', 'Gender', 'Date of birth', 'Time of birth', 'Place of birth'], title: 'Simple report preview' },
    hi: { h: 'पूरी रिपोर्ट लॉक है', sub: (n) => n + ' छोटे खंड, सादी भाषा में, हर भाषा में लगभग 4 छपे पृष्ठ (अंग्रेज़ी, हिंदी या हिंग्लिश)।', btn: (p) => 'पूरी रिपोर्ट खोलें · ₹' + p, note: 'यह रिपोर्ट केवल मनोरंजन एवं जानकारी हेतु है। किसी भी निर्णय या परिणाम के लिए हम किसी भी तरह ज़िम्मेदार नहीं हैं। अपने विवेक से ख़रीदें और उपयोग करें।', lbl: ['नाम', 'लिंग', 'जन्म तिथि', 'जन्म समय', 'जन्म स्थान'], title: 'सरल रिपोर्ट नमूना' },
    hl: { h: 'Poori report lock hai', sub: (n) => n + ' chhote chapters, aasaan bhasha mein, har bhasha mein lagbhag 4 printed pages (English, Hindi ya Hinglish).', btn: (p) => 'Poori report kholein · ₹' + p, note: 'Yeh computer se bani report hai. Zindagi ke zaroori faislon ke liye kisi yogya vyakti se salah zaroor lein.', lbl: ['Naam', 'Gender', 'Janma Tithi', 'Janma Samay', 'Janma Sthan'], title: 'Simple report preview (Hinglish)' }
  };
  const CSS = '*,*::before,*::after{box-sizing:border-box}html{-webkit-text-size-adjust:100%}'
    + 'body{margin:0 auto;max-width:44rem;padding:68px 18px 40px;font-family:Inter,-apple-system,BlinkMacSystemFont,"Noto Sans Devanagari",sans-serif;color:#1f2937;background:#fff;line-height:1.7;font-size:16px;text-align:left;overflow-wrap:anywhere}'
    + 'h1{font-family:Georgia,"Noto Serif Devanagari",serif;font-size:1.5rem;line-height:1.3;margin:0 0 .4rem;color:#1e293b}'
    + '.kicker{font-size:.75rem;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#8c4a27;margin:0 0 .3rem}'
    + '.box{background:#f8f7f4;border:1px solid #d6d3cb;border-left:4px solid #8c4a27;border-radius:4px;padding:.8rem 1rem;margin:1rem 0}.box p{margin:.3rem 0}'
    + '.lock{margin:1.4rem 0;padding:1.2rem;border-radius:18px;background:linear-gradient(160deg,#fff9ef,#f4eeff);border:1px solid #e7dcc4}'
    + '.lock h2{margin:0 0 .3rem;font-family:Georgia,"Noto Serif Devanagari",serif;font-size:1.15rem;color:#5E1224}.lock .sub{margin:0 0 .8rem;color:#6b5a48}'
    + '.lock ol{margin:0;padding-left:1.3rem;filter:blur(3.5px);opacity:.75;user-select:none;pointer-events:none}.lock li{margin:0 0 .25rem}'
    + '.cta{display:flex;justify-content:center;margin-top:1rem;position:sticky;bottom:12px}'
    + '.cta button{font:700 1rem -apple-system,system-ui,sans-serif;border:0;border-radius:999px;padding:12px 26px;color:#fff;cursor:pointer;background:linear-gradient(135deg,#ff9a3c,#ff6a3d);box-shadow:0 10px 26px -8px rgba(255,106,61,.65)}'
    + '.note{font-size:.85rem;color:#5b4a40;margin:1rem 0 0}@media(max-width:480px){body{padding:64px 14px 32px;font-size:15.5px}}';
  function preview(input, lang, opts) {
    if (!input || !input.dob || !input.tob) throw new Error('Missing birth details');
    const L = lang === 'hi' ? 'hi' : (lang === 'hl' ? 'hl' : 'en');
    const both = lang === 'bi';
    const price = String((opts && opts.price) || '');
    const rows = (l) => {
      const v = [input.name, input.gender, dobPretty(input.dob), time12(input.tob), input.place];
      return l.lbl.map((k, i) => '<p><b>' + esc(k) + ':</b> ' + esc(v[i]) + '</p>').join('');
    };
    const block = (l, titles) => '<div class="lock"><h2>🔒 ' + esc(l.h) + '</h2><p class="sub">' + esc(l.sub(titles.length)) + '</p><ol aria-hidden="true">'
      + titles.map((x) => '<li>' + esc(x) + '</li>').join('') + '</ol></div>';
    const lang1 = both ? ['en', 'hi'] : [L];
    const body = '<p class="kicker">' + esc(T[lang1[0]].title) + '</p><h1>' + esc(input.name) + '</h1>'
      + lang1.map((k) => '<div class="box">' + rows(T[k]) + '</div>').join('')
      + lang1.map((k) => block(T[k], TITLES[k])).join('')
      + '<div class="cta"><button type="button" data-kv3="unlock" data-product="v6">'
      + lang1.map((k) => esc(T[k].btn(price))).join(' · ') + '</button></div>'
      + lang1.map((k) => '<p class="note">' + esc(T[k].note) + '</p>').join('');
    return '<!DOCTYPE html><html lang="' + (L === 'hi' ? 'hi' : 'en') + '"><head><meta charset="utf-8">'
      + '<meta name="viewport" content="width=device-width, initial-scale=1"><title>' + esc(input.name) + ' - Simple report preview</title>'
      + '<style>' + CSS + '</style></head><body>' + body + '</body></html>';
  }
  global.KV3G1 = Object.assign(global.KV3G1 || {}, { preview: preview });
})(typeof globalThis !== 'undefined' ? globalThis : this);
