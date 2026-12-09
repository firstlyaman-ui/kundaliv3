"""Tiny transliterators: Devanagari -> Latin (syllables, names) and Latin -> Devanagari (person names)."""
import re
V={'अ':'a','आ':'aa','इ':'i','ई':'ee','उ':'u','ऊ':'oo','ऋ':'ri','ए':'e','ऐ':'ai','ओ':'o','औ':'au'}
M={'ा':'aa','ि':'i','ी':'ee','ु':'u','ू':'oo','ृ':'ri','े':'e','ै':'ai','ो':'o','ौ':'au','ं':'n','ँ':'n','ः':'h'}
C={'क':'k','ख':'kh','ग':'g','घ':'gh','ङ':'n','च':'ch','छ':'chh','ज':'j','झ':'jh','ञ':'n','ट':'t','ठ':'th','ड':'d','ढ':'dh','ण':'n',
   'त':'t','थ':'th','द':'d','ध':'dh','न':'n','प':'p','फ':'ph','ब':'b','भ':'bh','म':'m','य':'y','र':'r','ल':'l','व':'v','श':'sh','ष':'sh','स':'s','ह':'h'}
def d2l(s):
    out=[];i=0;s=s.replace('़','')
    while i<len(s):
        ch=s[i]
        if ch in C:
            base=C[ch]; nx=s[i+1] if i+1<len(s) else ''
            if nx=='्': out.append(base); i+=2; continue
            if nx in M: out.append(base+M[nx]); i+=2; continue
            end = (i+1==len(s)) or (not ('\u0900'<=nx<='\u097f'))
            out.append(base+('' if end and i>0 else 'a')); i+=1; continue
        if ch in V: out.append(V[ch])
        elif ch in M: out.append(M[ch])
        else: out.append(ch)
        i+=1
    r=''.join(out); return r[:1].upper()+r[1:]
# Latin -> Devanagari (heuristic for Indian names)
_LC=[('chh','छ'),('ksh','क्ष'),('kh','ख'),('gh','घ'),('ch','च'),('jh','झ'),('th','थ'),('dh','ध'),('ph','फ'),('bh','भ'),('sh','श'),('gy','ज्ञ'),
     ('k','क'),('g','ग'),('c','क'),('j','ज'),('t','त'),('d','द'),('n','न'),('p','प'),('b','ब'),('m','म'),('y','य'),('r','र'),('l','ल'),('v','व'),('w','व'),
     ('s','स'),('h','ह'),('f','फ़'),('z','ज़'),('q','क'),('x','क्स')]
_LV=[('aa','ा','आ'),('ai','ै','ऐ'),('au','ौ','औ'),('ee','ी','ई'),('ii','ी','ई'),('oo','ू','ऊ'),('ou','ौ','औ'),('a','','अ'),('e','े','ए'),('i','ि','इ'),('o','ो','ओ'),('u','ु','उ')]
DENTAL_T={'preet','geet','amit','sumit','rohit','mohit','ankit','lalit','vinit','sachit','arpit','kshitij','nitin','nitya','satya','aditya','chaitanya','gupta','mittal','datta','dutt','bhatt','seth','sethi','nath','kant','anant','vasant','hemant','shant','prashant','nishant','santosh','tanya','tanu','tarun','tushar','swati','preeti','neeti','jyoti','shanti','aarti','arti','kirti','murti','smriti','vinod','devendra','dev','deep','deepak','pradeep','sandeep','kuldeep','dinesh','mahendra','surendra','narendra','rajendra','jitendra','upendra','vijendra','madhu','agrawal','agarwal'}
def l2d(word):
    w=word.lower(); out='';i=0;prev_cons=False
    dental = True   # Indian names use the soft त/द far more often than ट/ड; the hard ones come from the name list
    while i<len(w):
        m=None
        for a,mat,ind in _LV:
            if w.startswith(a,i): m=(a,mat,ind);break
        if m:
            a,mat,ind=m
            if prev_cons: out+=mat
            else: out+=ind
            i+=len(a); prev_cons=False; continue
        for a,d in _LC:
            if w.startswith(a,i):
                if dental and a in('t','d','th','dh'): d={'t':'त','d':'द','th':'थ','dh':'ध'}[a]
                if a=='n' and i+1<len(w) and w[i+1] in 'kgcjtdpb' and prev_cons is False and out: out+='ं'; i+=1; prev_cons=False; break
                if prev_cons: out+='्'
                out+=d; i+=len(a); prev_cons=True; break
        else:
            out+=w[i]; i+=1; prev_cons=False
    # final short 'a' is dropped in Hindi pronunciation: 'vaibhav' already ends in consonant
    if w.endswith('a') and len(w)>3 and not w.endswith(('ia','ya','aa')): out=out  # e.g. 'Kedia' -> keep
    return out
COMMON={'agrawal':'अग्रवाल','agarwal':'अग्रवाल','aggarwal':'अग्रवाल','sharma':'शर्मा','singh':'सिंह','gupta':'गुप्ता','kumar':'कुमार','kumari':'कुमारी','verma':'वर्मा',
 'mishra':'मिश्रा','pandey':'पांडेय','tiwari':'तिवारी','yadav':'यादव','jain':'जैन','shah':'शाह','patel':'पटेल','mehta':'मेहता','iyer':'अय्यर','reddy':'रेड्डी','rao':'राव',
 'kedia':'केडिया','srivastava':'श्रीवास्तव','shukla':'शुक्ला','tripathi':'त्रिपाठी','dubey':'दुबे','chauhan':'चौहान','rathore':'राठौर','khan':'ख़ान','das':'दास','devi':'देवी',
 'monica':'मोनिका','priya':'प्रिया','ananya':'अनन्या','kavya':'काव्या','pooja':'पूजा','neha':'नेहा','riya':'रिया','sneha':'स्नेहा','anjali':'अंजलि','aditi':'अदिति',
 'rahul':'राहुल','amit':'अमित','arjun':'अर्जुन','aarav':'आरव','vivaan':'विवान','ram':'राम','krishna':'कृष्ण','shyam':'श्याम','mohan':'मोहन','ravi':'रवि','raj':'राज'}
# Indian cities, states and countries: a rule-based transliteration turns "Lucknow" into "लुक्क्नोव", so the usual spellings are listed here.
CITIES_HI = {
 'delhi':'दिल्ली','new':'नई','mumbai':'मुंबई','bombay':'मुंबई','kolkata':'कोलकाता','calcutta':'कोलकाता','chennai':'चेन्नई','madras':'चेन्नई','bengaluru':'बेंगलुरु','bangalore':'बेंगलुरु',
 'hyderabad':'हैदराबाद','secunderabad':'सिकंदराबाद','ahmedabad':'अहमदाबाद','pune':'पुणे','surat':'सूरत','jaipur':'जयपुर','lucknow':'लखनऊ','kanpur':'कानपुर','nagpur':'नागपुर','indore':'इंदौर',
 'bhopal':'भोपाल','patna':'पटना','vadodara':'वडोदरा','baroda':'वडोदरा','ghaziabad':'गाज़ियाबाद','ludhiana':'लुधियाना','agra':'आगरा','nashik':'नासिक','faridabad':'फ़रीदाबाद','meerut':'मेरठ',
 'rajkot':'राजकोट','varanasi':'वाराणसी','banaras':'बनारस','benares':'बनारस','srinagar':'श्रीनगर','aurangabad':'औरंगाबाद','dhanbad':'धनबाद','amritsar':'अमृतसर','prayagraj':'प्रयागराज','allahabad':'इलाहाबाद',
 'ranchi':'रांची','howrah':'हावड़ा','coimbatore':'कोयंबटूर','jabalpur':'जबलपुर','gwalior':'ग्वालियर','vijayawada':'विजयवाड़ा','jodhpur':'जोधपुर','madurai':'मदुरै','raipur':'रायपुर','kota':'कोटा',
 'guwahati':'गुवाहाटी','chandigarh':'चंडीगढ़','thiruvananthapuram':'तिरुवनंतपुरम','trivandrum':'तिरुवनंतपुरम','solapur':'सोलापुर','hubli':'हुबली','mysore':'मैसूर','mysuru':'मैसूरु','tiruchirappalli':'तिरुचिरापल्ली',
 'trichy':'तिरुचिरापल्ली','bareilly':'बरेली','aligarh':'अलीगढ़','moradabad':'मुरादाबाद','gorakhpur':'गोरखपुर','bikaner':'बीकानेर','udaipur':'उदयपुर','ajmer':'अजमेर','jamshedpur':'जमशेदपुर','cuttack':'कटक',
 'bhubaneswar':'भुवनेश्वर','dehradun':'देहरादून','haridwar':'हरिद्वार','rishikesh':'ऋषिकेश','mathura':'मथुरा','vrindavan':'वृंदावन','ayodhya':'अयोध्या','faizabad':'फ़ैज़ाबाद','bahraich':'बहराइच','gonda':'गोंडा',
 'sitapur':'सीतापुर','hardoi':'हरदोई','unnao':'उन्नाव','raebareli':'रायबरेली','rae':'रायबरेली','jhansi':'झाँसी','saharanpur':'सहारनपुर','muzaffarpur':'मुज़फ़्फ़रपुर','gaya':'गया','bhagalpur':'भागलपुर',
 'darbhanga':'दरभंगा','siliguri':'सिलीगुड़ी','durgapur':'दुर्गापुर','asansol':'आसनसोल','goa':'गोवा','panaji':'पणजी','shimla':'शिमला','jammu':'जम्मू','leh':'लेह','imphal':'इम्फाल','shillong':'शिलांग',
 'aizawl':'आइज़ोल','kohima':'कोहिमा','agartala':'अगरतला','itanagar':'ईटानगर','gangtok':'गंगटोक','pondicherry':'पुदुच्चेरी','puducherry':'पुदुच्चेरी','thane':'ठाणे','kalyan':'कल्याण','vasai':'वसई','navi':'नवी',
 'noida':'नोएडा','gurgaon':'गुड़गाँव','gurugram':'गुरुग्राम','kochi':'कोच्चि','cochin':'कोच्चि','kozhikode':'कोझिकोड','calicut':'कालीकट','thrissur':'त्रिशूर','mangalore':'मंगलुरु','mangaluru':'मंगलुरु',
 'belgaum':'बेलगाम','belagavi':'बेलगावी','visakhapatnam':'विशाखापत्तनम','vizag':'विशाखापत्तनम','guntur':'गुंटूर','nellore':'नेल्लोर','tirupati':'तिरुपति','warangal':'वारंगल','rohtak':'रोहतक','hisar':'हिसार',
 'panipat':'पानीपत','karnal':'करनाल','ambala':'अंबाला','jalandhar':'जालंधर','patiala':'पटियाला','bathinda':'बठिंडा','alwar':'अलवर','sikar':'सीकर','bhilwara':'भीलवाड़ा','bhilai':'भिलाई','bilaspur':'बिलासपुर',
 'korba':'कोरबा','ujjain':'उज्जैन','ratlam':'रतलाम','sagar':'सागर','rewa':'रीवा','satna':'सतना','nanded':'नांदेड़','kolhapur':'कोल्हापुर','amravati':'अमरावती','akola':'अकोला','latur':'लातूर','jalgaon':'जलगाँव',
 'dhule':'धुले','sangli':'सांगली','nadiad':'नडियाद','bhavnagar':'भावनगर','jamnagar':'जामनगर','junagadh':'जूनागढ़','gandhinagar':'गांधीनगर','mehsana':'मेहसाणा','anand':'आनंद','bharuch':'भरूच','vapi':'वापी',
 'salem':'सेलम','erode':'इरोड','tirunelveli':'तिरुनेलवेली','vellore':'वेल्लोर','thanjavur':'तंजावुर','kanyakumari':'कन्याकुमारी','ooty':'ऊटी','alappuzha':'अलप्पुझा','kollam':'कोल्लम','palakkad':'पालक्कड़',
 'uttar':'उत्तर','pradesh':'प्रदेश','madhya':'मध्य','maharashtra':'महाराष्ट्र','gujarat':'गुजरात','rajasthan':'राजस्थान','bihar':'बिहार','jharkhand':'झारखंड','odisha':'ओडिशा','orissa':'ओडिशा','bengal':'बंगाल','west':'पश्चिम',
 'assam':'असम','punjab':'पंजाब','haryana':'हरियाणा','uttarakhand':'उत्तराखंड','himachal':'हिमाचल','kerala':'केरल','karnataka':'कर्नाटक','tamil':'तमिल','nadu':'नाडु','telangana':'तेलंगाना','andhra':'आंध्र',
 'chhattisgarh':'छत्तीसगढ़','india':'भारत','nepal':'नेपाल','kathmandu':'काठमांडू','pokhara':'पोखरा','dhaka':'ढाका','colombo':'कोलंबो','karachi':'कराची','lahore':'लाहौर','dubai':'दुबई','london':'लंदन',
 'singapore':'सिंगापुर','sydney':'सिडनी','toronto':'टोरंटो','york':'यॉर्क','jersey':'जर्सी','california':'कैलिफ़ोर्निया','texas':'टेक्सास','usa':'अमेरिका',
}
COMMON.update({k: v for k, v in CITIES_HI.items() if k not in COMMON})

from .names_hi import NAMES_HI
COMMON = {**COMMON, **NAMES_HI}

def l2d_name(w):
    k=w.lower()
    if k in COMMON: return COMMON[k]
    if len(k) > 3 and k.endswith(('ary', 'ari', 'ery')): return l2d(k[:-3]) + 'री'      # Chaudhary, Tiwari: -री
    if len(k) > 3 and k.endswith('ey'): return l2d(k[:-2]) + 'े'                          # Dubey, Pandey
    if len(k) > 2 and k.endswith('y') and k[-2] not in 'aeiou': return l2d(k[:-1]) + 'ी'   # Chaudhry
    if len(k) > 2 and k.endswith('i') and k[-2] not in 'aeiou': return l2d(k[:-1]) + 'ी'   # Joshi, Negi, Kohli: a final i is long in Hindi
    if k.endswith('ia') and len(k)>3: return l2d(k[:-2])+'िया'
    if k.endswith('ya') and len(k)>3: return l2d(k[:-1])+'ा'
    if k.endswith('a') and len(k)>2 and k[-2] not in 'aeiou': return l2d(k[:-1])+'ा'
    return l2d(k)
def name_hi(name):
    # transliterate each Latin word, keeping commas and other punctuation ("Bahraich, Uttar Pradesh")
    name = re.sub(r"\b(Mohd|Md|Mohmd)\.", r"\1", ' '.join(name.split()), flags=re.I)   # "Mohd." is written out in Hindi
    return re.sub(r"[A-Za-z]+", lambda m: l2d_name(m.group(0)), name)
