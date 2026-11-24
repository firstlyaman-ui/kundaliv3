"""Shared Version 3 (Hindi-only) report builder: cover, मंगलाचरण, contents, खंड 1 (जन्म पत्रिका), खंड 3 (परिशिष्ट),
section numbering, TOC passes and lints.  The person build supplies P (facts + notes), ek_nazar() and khand2().
Calculations come only from engine.Chart / pyjhora.json / transits.json (identical to V2.1)."""
import sys, json, re, datetime as dt
sys.dont_write_bytecode=True
from pathlib import Path
from .engine import *
from .render_v3 import *
from .heads_v3 import *
class Report:
    def __init__(s,c,pj,tr,P,now=dt.datetime(2026,10,18,12,0),prepared=dt.date(2026,10,18)):
        s.c=c; s.pj=pj; s.tr=tr; s.P=P; s.NOW=now; s.PREPARED=prepared
        s.T=c.vimshottari(3); s.Y=yogini(c,2,2); s.TOC=[]
        s.ING=[]
        for nm in ['Saturn','Jupiter','Rahu']:
            for w,s0,s1 in tr[nm]:
                t=dt.datetime.fromisoformat(w)
                if now<=t<=dt.datetime(2030,2,1):
                    s.ING.append((nm,t,s0,s1))
                    if nm=='Rahu': s.ING.append(('Ketu',t,(s0+6)%12,(s1+6)%12))
        s.ING.sort(key=lambda x:x[1])
    # ---------- date helpers (every printed date comes from here) ----------
    def ds(s,k): return d_hi(s.T[k][0])
    def de(s,k): return d_hi(s.T[k][1])
    def dsb(s,k): return d_bi(s.T[k][0])
    def deb(s,k): return d_bi(s.T[k][1])
    def ingress(s,planet,to,year,n=0):
        L=sorted(dt.datetime.fromisoformat(w) for w,s0,s1 in s.tr[planet]+(s.tr.get('Jupiter_past',[]) if planet=='Jupiter' else []) if s1==to and dt.datetime.fromisoformat(w).year==year)
        return L[n]
    def ig(s,p,to,y,n=0): return d_hi(s.ingress(p,to,y,n))
    def igb(s,p,to,y,n=0): return d_bi(s.ingress(p,to,y,n))
    def cur(s,level):
        return [k for k in s.T if len(k)==level and s.T[k][0]<=s.NOW<s.T[k][1]][0]
    # ---------- sections ----------
    def sec(s,khand_no,key,title,body,newpage=False,num=True):
        n=sum(1 for k,_,_ in s.TOC if k==khand_no)+1
        s.TOC.append((khand_no,key,title)); keep=' keep' if len(re.sub('<[^>]+>','',body))<1400 else ''
        return f'<div class="sec{" pb" if newpage else ""}{keep}">{h2(title,f"{khand_no}.{n}" if num else None,id_=key)}{body}</div>'
    def render_head(s,h):
        o=''
        if h.get('formal'): o+=''.join(f'<p class="formal">{p}</p>' for p in h['formal'])
        if h.get('numbered'):
            o+='<ol class="num">'+''.join(f'<li><span class="formal">{f}</span>{saral(x)}</li>' for f,x in h['numbered'])+(f'<li><b style="color:{SAFF}">सुझाव:</b> {h["last"]}</li>' if h.get('last') else '')+'</ol>'
        if h.get('qa'): o+='<div class="qa">'+''.join(f'<div class="q">{q}</div><div class="a">{a}</div>' for q,a in h['qa'])+'</div>'
        if h.get('verdict'): o+=verdict(h['verdict'],h.get('ok',True))
        for t,body in h.get('sub',[]): o+=h3(t)+(f'<p class="formal">{body}</p>' if not body.startswith('<') else body)
        if h.get('html'): o+=h['html']
        if h.get('saral'): o+=saral(h['saral'])
        if h.get('caution'): o+=caution(CAUTION.get(h['caution'],h['caution']))
        if h.get('sujhav'): o+=sujhav(h['sujhav'])
        return o
    # ---------- front matter ----------
    def cover(s):
        c,P=s.c,s.P; b,it=chart_items_v3(c,1,'Asc')
        inv='<div class="cv-ganesh">॥ श्री गणेशाय नमः ॥</div>' if P.get('invocation',True) else ''
        return f'''<div class="cover"><div class="f1"></div><div class="f2"></div><div class="f3"></div><div class="in">
{inv}<div class="cv-om">{om_ornament(78)}</div>
<div class="cv-jp">जन्म पत्रिका</div><div class="cv-name">{P["hdr"]}</div>
<div class="cv-strip">{P["strip"]}</div>
<div class="cv-badges"><span class="cv-pill">संस्करण 3 · केवल हिंदी</span><span class="v3badge">V3<small>संस्करण</small></span></div>
<div class="cv-chart" style="width:92mm">{north_chart_v3(b,it,300,300,fs=16,numfs=12)}</div>
<div class="cap" style="margin-top:0">{P["cover_line"]}</div>
<div class="cv-saujanya"><div class="s">सौजन्य</div><div class="b1">शुभम केडिया</div><div class="b2">Shubham Kedia</div>
<div class="cv-date">दिनांक: {d_hi(s.PREPARED)}</div><div class="cv-private">PRIVATE · निजी पत्रिका</div></div>
</div></div>'''
    def mangalacharan(s):
        sh,src,bh=MANGAL_SHLOKA
        howto=['पत्रिका तीन खंडों में है: <b>खंड 1 जन्म पत्रिका</b> (गणना एवं कुंडलियाँ), <b>खंड 2 कुंडली फल</b> (फलादेश) और <b>खंड 3 तकनीकी परिशिष्ट</b> (विस्तृत तालिकाएँ, शब्दावली)।',
         'खंड 2 के हर शीर्षक में पहले शास्त्रीय शैली का वाक्य है, फिर <b>"सरल शब्दों में"</b> उसका आसान अर्थ, और अंत में <b>सुझाव</b>।',
         'तालिकाओं में तिथि 31-10-2026 के रूप में और वाक्यों में 31 अक्टूबर 2026 के रूप में लिखी है। समय भारतीय मानक समय (घंटे) में है।',
         '(व) = वक्री, (अ) = अस्त। हर ग्रह का अपना रंग है, जो पूरी पत्रिका में एक जैसा रखा गया है।',
         'फल प्रवृत्तियाँ एवं संभावनाएँ हैं, निश्चित घटनाएँ नहीं। स्वास्थ्य, धन एवं कानूनी विषयों में सदा संबंधित विशेषज्ञ की सलाह को प्राथमिकता दें।']+s.P.get('howto_extra',[])
        return f'''<div class="pg-front mangal">{h2("मंगलाचरण",center=True,id_="mangal")}
<div class="shloka-box"><div class="shloka">{sh}</div><div class="src">({src})</div></div>
<p style="text-align:center;font-family:Mukta;font-size:11.4pt"><b style="color:{MAROON}">भावार्थ:</b> {bh}</p>
<div class="howto"><h3>यह पत्रिका कैसे पढ़ें</h3><ul class="pts">{"".join(f"<li>{x}</li>" for x in howto)}</ul></div></div>'''
    # ---------- खंड 1 ----------
    def khand1(s):
        c,P,N=s.c,s.P,s.P['notes']; T=s.T
        o='<div class="pg-jp">'+khand('खंड 1 · जन्म पत्रिका','जन्म के समय की गणना, पंचांग, कुंडलियाँ एवं दशाएँ')
        o+=s.sec(1,'janma','जन्म विवरण एवं जन्मकालीन पंचांग',kv2(birth_block(c,P),panchang_block(c))+f'<p class="fn">{N["janma_fn"]}</p>')
        o+=s.sec(1,'avak','अवकहड़ा चक्र एवं घात चक्र',kv2(avakahada_block(c,P.get('nak_paya')),ghaat_block(c)+'<div class="kvh">गुण-मिलान हेतु मुख्य बिंदु</div>'+f'<p class="small">{N["avak_note"]}</p>')+saral(N['avak_saral']),True)
        o+=s.sec(1,'graha','ग्रह स्पष्ट एवं जन्म कुंडली',planets_table(c,s.pj)+charts_page(c,P),True)
        o+=s.sec(1,'charts','चंद्र, नवांश एवं भाव चलित कुंडली · भाव स्पष्ट',charts_small(c,P.get('d9_note','जीवनसाथी, आंतरिक बल'))+'<div class="kvh">भाव स्पष्ट (श्रीपति पद्धति)</div>'+bhava_table(c),True)
        o+=s.sec(1,'shodash','षोडशवर्ग कुंडलियाँ',varga_minis(c)+f'<p class="fn">प्रत्येक वर्ग कुंडली का पहला घर उस वर्ग का लग्न है; (व) = वक्री। राशियों एवं शुभाशुभ की पूरी सारणी खंड 3 में है। {N.get("shodash_fn","")}</p>',True)
        o+=s.sec(1,'tara','तारा चक्र',tara_table(c),True)
        bal=c.dasha_balance_years; md0=VIM[int(c.pos["Moon"]/(40/3))%9]
        chain=max([k for k,(a,b) in T.items() if a<=c.local<b],key=len)
        o+=s.sec(1,'vim','विंशोत्तरी महादशा एवं अंतर्दशा',f'<p class="small" style="text-align:center">भोग्य दशा: <b>{PL_HI[md0]} {int(bal)} वर्ष {int((bal%1)*12)} मास {int(((bal%1)*12%1)*30.4375)} दिन</b> · जन्मकालीन दशा: {"–".join(PL_HI[k] for k in chain)} · नारंगी पंक्ति = वर्तमान</p>'+md_grid(c,T,s.NOW)+f'<p class="fn">जन्म से पहले समाप्त हुई अंतर्दशाएँ "—" से दिखाई गई हैं। आयु = उस महादशा के आरंभ एवं समाप्ति पर आयु (व = वर्ष, मा = मास)। {N.get("vim_fn","")}</p>')
        mds=P['adpd_mds']
        o+=s.sec(1,'adpd','विंशोत्तरी अंतर्दशा एवं प्रत्यंतर दशाएँ',f'<p class="small" style="text-align:center">{N["adpd_intro"]} · प्रत्येक प्रत्यंतर की <b>आरंभ एवं समाप्ति</b>, दोनों तिथियाँ</p>'+adpd_grid(c,T,s.NOW,mds)+'<p class="fn">प्र. = प्रत्यंतर (संक्षेप: सू चं मं बु गु शु श रा के)। दशा-तिथियाँ अलग-अलग सॉफ़्टवेयर में प्रायः ±1 दिन भिन्न आती हैं; विवरण खंड 3 में।</p>',True)
        o+=s.sec(1,'yogini','योगिनी दशा',yogini_table(c,s.Y,s.NOW)+saral(N['yogini_saral']),True)
        t1,t2,cyc,segs=sadesati_tables(c,s.tr,s.pj,s.NOW)
        o+=s.sec(1,'sadetab','शनि की साढ़ेसाती एवं ढैया तालिका',t1+'<div class="kvh">ढैया (कंटक एवं अष्टम)</div>'+t2+f'<p class="fn">(व) = शनि वक्री होकर उस राशि में लौटा। अष्टकवर्ग में शनि के भिन्नाष्टक एवं सर्वाष्टक के अंक: अधिक अंक वाली राशि में शनि का भ्रमण अपेक्षाकृत सहज माना जाता है। {N["sade_fn"]}</p>',True)
        o+=s.sec(1,'sudarshan','सुदर्शन चक्र','<p class="small" style="text-align:center">आंतरिक वृत्त: जन्म (लग्न) कुंडली · मध्य वृत्त: चंद्र कुंडली · बाह्य वृत्त: सूर्य कुंडली · अंक = राशि क्रमांक</p>'+sudarshan_block(c)+legend_planets(AB_HI,PL_HI)+saral(N['sudarshan_saral']),True)
        return o+'</div>'
    # ---------- खंड 3 ----------
    def khand3(s,ver_html,dashanote_html,meth_extra=()):
        c=s.c
        o='<div class="pg-tech pb">'+khand('खंड 3 · तकनीकी परिशिष्ट','पाठकों एवं विस्तृत गणना देखने वालों के लिए')
        o+='<p class="small" style="text-align:center">खंड 2 का फलादेश पढ़ने के लिए यह खंड आवश्यक नहीं। हर तालिका सीधे गणना से बनी है।</p>'
        o+=s.sec(3,'kp','ग्रह स्पष्ट (विस्तृत, के.पी.)',planets_kp_table(c))
        o+=s.sec(3,'panchdha','पंचधा मैत्री',maitri_table(c))
        o+=s.sec(3,'shadbala','षड्बल एवं भाव बल',shadbala_table(c,s.pj,s.P.get('pl_ratio')),True)
        o+=s.sec(3,'ashtak','अष्टकवर्ग · भिन्नाष्टक · सर्वाष्टक',ashtaka_table(c,s.pj))
        o+=s.sec(3,'sarani','षोडशवर्ग सारणी','<div class="tight">'+vargas_tables(c)+'</div>',True)
        o+=s.sec(3,'gtable','गोचर तालिका',gochar_table(c,s.NOW,s.ING),True)
        o+=s.sec(3,'satyapan',s.P.get('ver_title','सत्यापन'),ver_html,True)
        o+=s.sec(3,'dashanote','दशा तिथियों पर टिप्पणी (±1 दिन)',dashanote_html)
        o+=s.sec(3,'shabdavali','संक्षिप्त शब्दावली',glossary_html(),True)
        meth=['<b>गणना:</b> लाहिड़ी (चित्रपक्ष) अयनांश, ट्रू (न्यूटेशन सहित); पूर्ण-राशि भाव; राहु-केतु मध्यम नोड (स्पष्ट नोड संदर्भ हेतु); वक्री गति-चिह्न से; अस्त शास्त्रीय सीमाओं से।',
              '<b>षड्बल, भाव बल, अष्टकवर्ग एवं योगिनी दशा:</b> भाव चलित श्रीपति पद्धति से; राशि-परिवर्तन की तिथियाँ सटीक मूल-खोज (सेकंड-स्तर) से; विंशोत्तरी दशा वास्तविक नाक्षत्र सौर वर्ष से।',
              *meth_extra,
              '<b>नैतिकता:</b> इस पत्रिका में भय उत्पन्न करने वाले शब्द, आयु-संबंधी कथन, तांत्रिक अनुष्ठान अथवा महँगे उपाय जानबूझकर नहीं दिए गए हैं; निर्माण के समय स्वचालित शब्द-जाँच की गई है।']
        o+=s.sec(3,'paddhati','गणना पद्धति एवं अस्वीकरण','<ul class="pts">'+''.join(f'<li>{m}</li>' for m in meth)+'</ul>'+caution('<b>अस्वीकरण:</b> '+CAUTION['disclaimer'])+'<div class="caution" id="legaldisc"><p style="margin:0" lang="hi"><b>ज़रूरी सूचना:</b> यह रिपोर्ट केवल मनोरंजन, मार्गदर्शन और आध्यात्मिक रुचि के लिए है। ज्योतिष एक पारंपरिक विश्वास-पद्धति है; इसके फल प्रमाणित नहीं किए जा सकते और किसी परिणाम की गारंटी नहीं दी जाती। यह चिकित्सा, कानूनी, वित्तीय या वैवाहिक सलाह नहीं है। उपाय केवल सुझाव हैं। रिपोर्ट ख़रीदना आपका अपना फ़ैसला और जोखिम है। कोई रिफ़ंड नहीं: किसी भी ख़रीद (अपग्रेड सहित) पर रिफ़ंड नहीं दिया जाता। ख़रीद अपने जोखिम पर।</p><p style="margin:0" lang="en"><b>Disclaimer:</b> This report is for entertainment, guidance and spiritual interest only. Astrology is a traditional belief system; its results cannot be verified and no outcome is guaranteed. It is not medical, legal, financial or marital advice. Remedies are suggestions only. Buying the report is your own choice and at your own risk. No refunds: no purchase (including an upgrade) is refundable. Purchase at your own risk.</p><p style="margin:0.8em 0 0" lang="hi"><b>यह कंप्यूटर द्वारा बनी रिपोर्ट है। जीवन के महत्वपूर्ण निर्णयों के लिए किसी योग्य ज्योतिषी से परामर्श अवश्य लें।</b></p><p style="margin:0" lang="en"><b>This is a computer-generated report. For important life decisions, please consult a qualified astrologer.</b></p></div>'+'<p class="small" style="text-align:center;margin-top:4mm">शुभम केडिया · निजी पत्रिका, संस्करण 3 · तैयार: '+d_hi(s.PREPARED)+'</p><div class="shubh">॥ शुभमस्तु ॥</div><div class="shubh2">'+s.P.get('closing_wish','आपका जीवन मंगलमय हो।')+'</div>')
        return o+'</div>'
    KH={1:'खंड 1 · जन्म पत्रिका',2:'खंड 2 · कुंडली फल',3:'खंड 3 · तकनीकी परिशिष्ट'}
    def tocpage(s,pages):
        cols={1:'',2:'',3:''}; cnt={1:0,2:0,3:0}
        for kh,key,title in s.TOC:
            cnt[kh]+=1; cols[kh]+=f'<div class="row"><span class="t">{kh}.{cnt[kh]} {title}</span><span class="dots"></span><span class="p">{pages.get(key,"")}</span></div>'
        fr=f'<div class="row"><span class="t">मंगलाचरण · यह पत्रिका कैसे पढ़ें</span><span class="dots"></span><span class="p">2</span></div><div class="row"><span class="t">एक नज़र में</span><span class="dots"></span><span class="p">{pages.get("glance","")}</span></div>'
        return f'<div class="pg-front pb toc">{h2("विषय-सूची",center=True,id_="toc")}<div class="cols"><div><h3>आरंभ</h3>{fr}<h3>{s.KH[1]}</h3>{cols[1]}<h3>{s.KH[3]}</h3>{cols[3]}</div><div><h3>{s.KH[2]}</h3>{cols[2]}</div></div></div>'
    def build(s,html_path,out_pdf,ek_nazar,khand2,khand3_args):
        html_path=Path(html_path); out_pdf=Path(out_pdf)
        def one(pages):
            s.TOC.clear()
            k1=s.khand1(); k2=khand2(s); k3=s.khand3(*khand3_args(s))
            body=s.cover()+s.mangalacharan()+s.tocpage(pages)+ek_nazar(s)+k1+k2+k3
            html=f'<!doctype html><html lang="hi"><head><meta charset="utf-8"><title>{s.P["hdr"]} · जन्म पत्रिका · संस्करण 3</title><style>{css(s.P["hdr"])}</style></head><body>{body}</body></html>'
            html_path.write_text(html); print_pdf(str(html_path),str(out_pdf)); return html
        html=one({})
        eth=ethics_lint(html); sp=spelling_lint(html)
        print('ethics hits:',eth,'spelling hits:',sp)
        if eth: raise SystemExit('ETHICS LINT FAILED: '+', '.join(eth))
        keys=[('glance','एक नज़र में')]+[(k,t) for _,k,t in s.TOC]
        pages,n=locate_pages(out_pdf,keys,start=3); stable=False
        for it in range(3):
            one(pages); p2,n2=locate_pages(out_pdf,keys,start=3)
            if p2==pages: stable=True; break
            pages=p2
        print('pages',n2,'stable',stable,'missing',[k for k,_ in keys if k not in p2])
        json.dump(dict(pages=p2,toc=s.TOC,n=n2),open(html_path.parent/'toc_pages.json','w'),ensure_ascii=False,indent=0)
        return p2,n2
