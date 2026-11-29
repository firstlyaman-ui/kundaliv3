/* V6 simple-report FULL renderer. Served only to a paid V6 unlock (GET /api/v6/full.js?k=<ticket>).
   Adds KV3G1.build(input, lang) -> full HTML document for the report sheet. */
(function (global) {
  'use strict';

  // Verified coordinates for quick city selection
  const CITIES = [
    { name: 'Bahraich, Uttar Pradesh, India', lat: 27.5743, lon: 81.5959, tz: 5.5 },
    { name: 'Barhni, Siddharthnagar, Uttar Pradesh, India', lat: 27.4972, lon: 82.7861, tz: 5.5 },
    { name: 'Lucknow, Uttar Pradesh, India', lat: 26.8467, lon: 80.9462, tz: 5.5 },
    { name: 'New Delhi, India', lat: 28.6139, lon: 77.2090, tz: 5.5 },
    { name: 'Mumbai, Maharashtra, India', lat: 19.0760, lon: 72.8777, tz: 5.5 },
    { name: 'Bengaluru, Karnataka, India', lat: 12.9716, lon: 77.5946, tz: 5.5 },
    { name: 'Kolkata, West Bengal, India', lat: 22.5726, lon: 88.3639, tz: 5.5 },
    { name: 'Jaipur, Rajasthan, India', lat: 26.9124, lon: 75.7873, tz: 5.5 },
    { name: 'Varanasi, Uttar Pradesh, India', lat: 25.3176, lon: 82.9739, tz: 5.5 },
    { name: 'Gorakhpur, Uttar Pradesh, India', lat: 26.7606, lon: 83.3732, tz: 5.5 },
    { name: 'Hyderabad, Telangana, India', lat: 17.3850, lon: 78.4867, tz: 5.5 },
    { name: 'Pune, Maharashtra, India', lat: 18.5204, lon: 73.8567, tz: 5.5 },
    { name: 'Ahmedabad, Gujarat, India', lat: 23.0225, lon: 72.5714, tz: 5.5 },
    { name: 'Kathmandu, Nepal', lat: 27.7172, lon: 85.3240, tz: 5.75 },
    { name: 'Krishnanagar, Lumbini, Nepal', lat: 27.5167, lon: 82.8000, tz: 5.75 },
    { name: 'London, United Kingdom', lat: 51.5072, lon: -0.1276, tz: 0.0 },
    { name: 'New York, USA', lat: 40.7128, lon: -74.0060, tz: -5.0 }
  ];

  // Grounded slow-planet Saturn sidereal transit windows (2025–2038, Prakash Astrologer / Drik Panchang)
  const SATURN_TRANSITS = [
    { sign: 11, start: '2025-03-29', end: '2027-06-02', label: 'Mar 2025 – Jun 2027' },
    { sign: 0,  start: '2027-06-02', end: '2030-04-17', label: 'Jun 2027 – Apr 2030' },
    { sign: 1,  start: '2030-04-17', end: '2032-05-30', label: 'Apr 2030 – May 2032' },
    { sign: 2,  start: '2032-05-30', end: '2034-07-12', label: 'May 2032 – Jul 2034' },
    { sign: 3,  start: '2034-07-12', end: '2036-08-27', label: 'Jul 2034 – Aug 2036' },
    { sign: 4,  start: '2036-08-27', end: '2038-10-22', label: 'Aug 2036 – Oct 2038' }
  ];

  const DASHA_ORDER = [
    { lord: 'Ketu', years: 7 }, { lord: 'Venus', years: 20 }, { lord: 'Sun', years: 6 },
    { lord: 'Moon', years: 10 }, { lord: 'Mars', years: 7 }, { lord: 'Rahu', years: 18 },
    { lord: 'Jupiter', years: 16 }, { lord: 'Saturn', years: 19 }, { lord: 'Mercury', years: 17 }
  ];

  const SIGNS = ['Aries','Taurus','Gemini','Cancer','Leo','Virgo','Libra','Scorpio','Sagittarius','Capricorn','Aquarius','Pisces'];
  const D2R = Math.PI / 180;
  const R2D = 180 / Math.PI;
  const norm360 = (x) => ((x % 360) + 360) % 360;

  // --- Pure-JS Sidereal Lahiri Ephemeris (Jean Meeus algorithms) ---
  function julianDay(year, month, day, utHours) {
    let y = year, m = month;
    if (m <= 2) { y -= 1; m += 12; }
    const A = Math.floor(y / 100);
    const B = 2 - A + Math.floor(A / 4);
    return Math.floor(365.25 * (y + 4716)) + Math.floor(30.6001 * (m + 1)) + day + utHours / 24 + B - 1524.5;
  }

  function lahiriAyanamsa(jd) {
    // IAU Chitra Paksha linear precession anchored at J2000 (23°51'11" = 23.853056°)
    const T = (jd - 2451545.0) / 36525.0;
    return 23.853056 + T * 1.396971 + T * T * 0.000308;
  }

  function computeChart(input) {
    const [yr, mo, dy] = input.dob.split('-').map(Number);
    const [hr, mn] = input.tob.split(':').map(Number);
    const utHours = hr + mn / 60 - input.tz;
    const jd = julianDay(yr, mo, dy, utHours);
    const T = (jd - 2451545.0) / 36525.0;
    let ayan = lahiriAyanamsa(jd);

    // 1. Tropical Sun (Meeus algorithm)
    const L0 = norm360(280.46646 + 36000.76983 * T + 0.0003032 * T * T);
    const M = norm360(357.52911 + 35999.05029 * T - 0.0001537 * T * T);
    const C = (1.914602 - 0.004817 * T) * Math.sin(M * D2R)
            + (0.019993 - 0.000101 * T) * Math.sin(2 * M * D2R)
            + 0.000289 * Math.sin(3 * M * D2R);
    const sunTrop = norm360(L0 + C);

    // 2. Tropical Moon (Meeus algorithm, primary terms)
    const Lp = norm360(218.3164477 + 481267.88123421 * T - 0.0015786 * T * T);
    const D  = norm360(297.8501921 + 445267.1114034 * T - 0.0018819 * T * T);
    const Mm = norm360(134.9633964 + 477198.8675055 * T + 0.0087414 * T * T);
    const F  = norm360(93.2720950  + 483202.0175233 * T - 0.0036539 * T * T);
    const moonCorr = 6.288774 * Math.sin(Mm * D2R)
                   + 1.274027 * Math.sin((2 * D - Mm) * D2R)
                   + 0.658314 * Math.sin(2 * D * D2R)
                   + 0.213618 * Math.sin(2 * Mm * D2R)
                   - 0.185116 * Math.sin(M * D2R)
                   - 0.114332 * Math.sin(2 * F * D2R)
                   + 0.058793 * Math.sin((2 * D - 2 * Mm) * D2R)
                   + 0.057066 * Math.sin((2 * D - M - Mm) * D2R)
                   + 0.053322 * Math.sin((2 * D + Mm) * D2R);
    const moonTrop = norm360(Lp + moonCorr);

    // 3. Mean Lunar Node (Rahu) & Ketu
    const rahuTrop = norm360(125.04452 - 1934.136261 * T + 0.0020708 * T * T);

    // 4. Tropical Ascendant (Lagna) via GMST & mean obliquity
    const gmst = norm360(280.46061837 + 360.98564736629 * (jd - 2451545.0) + 0.000387933 * T * T);
    const lst = norm360(gmst + input.lon);
    const eps = (23.439291 - 0.0130042 * T) * D2R;
    const ramc = lst * D2R;
    const latR = input.lat * D2R;
    const ascTrop = norm360(Math.atan2(Math.cos(ramc), -(Math.sin(ramc) * Math.cos(eps) + Math.tan(latR) * Math.sin(eps))) * R2D);

    // 5. Sidereal Longitudes (prefer exact server Swiss Ephemeris when available)
    let lagna = norm360(ascTrop - ayan);
    let sun   = norm360(sunTrop - ayan);
    let moon  = norm360(moonTrop - ayan);
    let rahu  = norm360(rahuTrop - ayan);
    let ketu  = norm360(rahu + 180);
    if (input && input.sweph && typeof input.sweph.lagna === 'number') {
      if (typeof input.sweph.ayan === 'number') ayan = input.sweph.ayan;
      lagna = norm360(input.sweph.lagna);
      if (typeof input.sweph.sun === 'number') sun = norm360(input.sweph.sun);
      if (typeof input.sweph.moon === 'number') moon = norm360(input.sweph.moon);
      if (typeof input.sweph.rahu === 'number') rahu = norm360(input.sweph.rahu);
      if (typeof input.sweph.ketu === 'number') ketu = norm360(input.sweph.ketu);
    }

    const lagnaSign = Math.floor(lagna / 30);
    const lagnaDeg  = lagna % 30;
    const moonSign  = Math.floor(moon / 30);
    const sunSign   = Math.floor(sun / 30);
    const rahuSign  = Math.floor(rahu / 30);
    const borderSensitive = (lagnaDeg < 2.0 || lagnaDeg > 28.0);

    // 6. Age calculation relative to current date
    const now = new Date();
    const dobDate = new Date(yr, mo - 1, dy, hr, mn);
    let ageYears = (now - dobDate) / (365.2425 * 86400000);
    if (ageYears < 0) ageYears = 0;
    const fullY = Math.floor(ageYears);
    const fullM = Math.floor((ageYears - fullY) * 12);

    // 7. Vimshottari Dasha from Moon longitude
    const nakSpan = 360 / 27;
    const nakIdx = Math.floor(moon / nakSpan);
    const nakRemFrac = 1 - ((moon % nakSpan) / nakSpan);
    const startIdx = nakIdx % 9;
    const dashas = [];
    let cursorMs = dobDate.getTime();
    for (let k = 0; k < 9; k++) {
      const d = DASHA_ORDER[(startIdx + k) % 9];
      const durY = k === 0 ? d.years * nakRemFrac : d.years;
      const startD = new Date(cursorMs);
      const endMs = cursorMs + durY * 365.2425 * 86400000;
      const endD = new Date(endMs);
      dashas.push({ lord: d.lord, start: startD, end: endD, durYears: durY });
      cursorMs = endMs;
    }
    const activeDasha = dashas.find(d => now >= d.start && now < d.end) || dashas[0];
    const nextDashaIdx = (dashas.indexOf(activeDasha) + 1) % dashas.length;
    const nextDasha = dashas[nextDashaIdx];

    // 8. Check 2025–2038 heavy Saturn cycle relative to Moon sign (12th, 1st, 2nd from Moon)
    const heavySigns = [ (moonSign + 11) % 12, moonSign, (moonSign + 1) % 12 ];
    const peakSign = moonSign;
    const heavyWindows = SATURN_TRANSITS.filter(t => heavySigns.includes(t.sign));
    const peakWindow = SATURN_TRANSITS.find(t => t.sign === peakSign);

    return {
      input, ayan, lagna, lagnaSign, lagnaDeg, borderSensitive,
      moon, moonSign, sun, sunSign, rahu, rahuSign, ketu,
      ageYears, fullY, fullM,
      ageStage: fullY < 14 ? 'child' : (fullY < 24 ? 'youth' : (fullY < 55 ? 'adult' : 'senior')),
      dashas, activeDasha, nextDasha, heavyWindows, peakWindow,
      houseOfMoon: ((moonSign - lagnaSign + 12) % 12) + 1,
      houseOfSun: ((sunSign - lagnaSign + 12) % 12) + 1
    };
  }

  // --- Plain-Language Trait Archetypes by Rising Element & Moon Temperament (Zero Jargon!) ---
  const RISING_PROFILES = [
    // 0 Aries
    { en: { core: 'direct, action-oriented, and naturally pioneering', blind: 'impatience and jumping in before checking all details', study: 'hands-on challenges, sports, engineering, entrepreneurship, and leadership', health: 'head tension, hurried eating, and minor sports scrapes' },
      hi: { core: 'सीधा, ऊर्जावान और पहल करने वाला', blind: 'अधीरता और पूरी बात जाँचे बिना आगे बढ़ जाना', study: 'प्रायोगिक चुनौतियाँ, खेल, इंजीनियरिंग, व्यवसाय और नेतृत्व', health: 'सिरदर्द, जल्दबाज़ी में खाना और खेल में छोटी चोटें' },
      hl: { core: 'direct, energetic aur pehal karne wala', blind: 'impatience aur poori detail check kiye bina jump kar jaana', study: 'hands-on challenges, sports, engineering, business aur leadership', health: 'head tension, jaldbazi mein khana aur chhoti sports chotein' } },
    // 1 Taurus
    { en: { core: 'steady, practical, patient, and deeply grounded', blind: 'stubbornness when asked to change routines suddenly', study: 'finance, design, architecture, agriculture, hospitality, and steady skill-building', health: 'throat sensitivity, sweet cravings, and sluggishness without daily movement' },
      hi: { core: 'स्थिर, व्यावहारिक, धैर्यवान और ज़मीन से जुड़ा', blind: 'अचानक बदलाव करने पर ज़िद पकड़ लेना', study: 'वित्त, डिज़ाइन, आर्किटेक्चर, व्यवसाय और धैर्यपूर्वक कौशल निर्माण', health: 'गले की संवेदनशीलता, मीठे की चाह और व्यायाम न करने पर आलस्य' },
      hl: { core: 'steady, practical, patient aur grounded', blind: 'achanak routine badalne par zidd pakad lena', study: 'finance, design, architecture, business aur steady skill-building', health: 'throat sensitivity, sweet cravings aur exercise ke bina sluggishness' } },
    // 2 Gemini
    { en: { core: 'quick-witted, observant, curious, and expressive', blind: 'scattered focus, impatience with slow steps, and blunt speech when frustrated', study: 'communication, analytics, technology, finance, writing, and law', health: 'nervous restlessness, irregular sleep, and digestion affected by stress' },
      hi: { core: 'तेज़-तर्रार, जिज्ञासु, बारीकी से देखने वाला और संवाद में कुशल', blind: 'ध्यान भटकना, धीमे काम से ऊबना और गुस्से में सीधे शब्द बोल देना', study: 'संवाद, विश्लेषण, तकनीक, वित्त, लेखन और कानून', health: 'दिमागी बेचैनी, अनियमित नींद और तनाव से पाचन प्रभावित होना' },
      hl: { core: 'quick-witted, observant, curious aur expressive', blind: 'scattered focus, slow steps se impatience aur frustration mein blunt speech', study: 'communication, analytics, technology, finance, writing aur law', health: 'nervous restlessness, irregular sleep aur stress se digestion affect hona' } },
    // 3 Cancer
    { en: { core: 'warm-hearted, protective, intuitive, and deeply loyal to family', blind: 'taking criticism too personally and holding onto hurt feelings quietly', study: 'healthcare, psychology, hospitality, teaching, management, and finance', health: 'stomach sensitivity, mood-linked appetite, and seasonal cold/chest care' },
      hi: { core: 'स्नेही, संवेदनशील, सहज समझ वाला और परिवार के प्रति बेहद वफादार', blind: 'आलोचना को दिल पर लेना और मन की चोट चुपचाप रखना', study: 'स्वास्थ्य सेवा, मनोविज्ञान, शिक्षण, प्रबंधन और वित्त', health: 'पेट की संवेदनशीलता, मूड के अनुसार भूख और मौसमी सर्दी-जुकाम' },
      hl: { core: 'warm-hearted, protective, intuitive aur family ke liye loyal', blind: 'criticism ko dil par lena aur hurt feelings chupchaap rakhna', study: 'healthcare, psychology, teaching, management aur finance', health: 'stomach sensitivity, mood ke hisaab se bhookh aur seasonal cold care' } },
    // 4 Leo
    { en: { core: 'confident, dignified, generous, and naturally drawn to leadership', blind: 'strong pride that dislikes being corrected publicly or ignored', study: 'management, public administration, law, creative direction, and entrepreneurship', health: 'internal heat, acidity, eye/back strain, and pushing past fatigue' },
      hi: { core: 'आत्मविश्वासी, गरिमापूर्ण, उदार और स्वाभाविक नेतृत्व क्षमता वाला', blind: 'तेज़ स्वाभिमान जिसे सबके सामने टोकना या अनदेखा करना चुभ जाता है', study: 'प्रबंधन, प्रशासन, कानून, रचनात्मक नेतृत्व और उद्यमिता', health: 'शरीर की गर्मी, एसिडिटी, आँख/पीठ का तनाव और थकान में भी काम करते रहना' },
      hl: { core: 'confident, dignified, generous aur natural leadership wala', blind: 'strong pride jise sabke saamne tokna ya ignore karna chubh jaata hai', study: 'management, administration, law, creative leadership aur business', health: 'internal heat, acidity, eye/back strain aur thakan ignore karna' } },
    // 5 Virgo
    { en: { core: 'methodical, analytical, detail-oriented, and quietly perfectionist', blind: 'overthinking, self-criticism, and sharp words when others are careless', study: 'finance, accounting, technology, data analysis, medicine, consulting, and operations', health: 'digestion/acidity, late-night overthinking, and stress headaches' },
      hi: { core: 'व्यवस्थित, विश्लेषणात्मक, बारीकी पर ध्यान देने वाला और सटीक', blind: 'ज़्यादा सोचना, खुद पर दबाव डालना और लापरवाही देखकर सख्त बोल देना', study: 'वित्त, लेखा, तकनीक, डेटा विश्लेषण, चिकित्सा, कंसल्टिंग और संचालन', health: 'पाचन/एसिडिटी, रात को ज़्यादा सोचना और तनाव से सिरदर्द' },
      hl: { core: 'methodical, analytical, detail-oriented aur perfectionist', blind: 'overthinking, khud par pressure aur laparwahi dekhkar sharp bol dena', study: 'finance, accounting, tech, data analytics, medicine, consulting aur operations', health: 'digestion/acidity, late-night overthinking aur stress headaches' } },
    // 6 Libra
    { en: { core: 'diplomatic, fair-minded, tasteful, and socially perceptive', blind: 'hesitating too long on tough choices to keep everyone happy', study: 'law, diplomacy, design, marketing, business partnerships, and consulting', health: 'lower-back care, hydration/kidney balance, and sleep rhythm' },
      hi: { core: 'संतुलित, न्यायप्रिय, सुंदर समझ वाला और व्यवहारकुशल', blind: 'सबको खुश रखने के चक्कर में कठिन निर्णय लेने में देरी करना', study: 'कानून, डिज़ाइन, मार्केटिंग, व्यावसायिक साझेदारी और परामर्श', health: 'कमर की देखभाल, पर्याप्त पानी पीना और नियमित नींद' },
      hl: { core: 'diplomatic, fair-minded, tasteful aur socially smart', blind: 'sabko khush rakhne ke chakkar mein tough decisions delay karna', study: 'law, design, marketing, business partnerships aur consulting', health: 'lower-back care, hydration aur regular sleep rhythm' } },
    // 7 Scorpio
    { en: { core: 'watchful, dignified, deeply perceptive, and quietly determined', blind: 'keeping feelings locked inside and speaking bluntly when provoked', study: 'research, medicine, engineering, finance, law, strategy, and competitive exams', health: 'picky eating, bottled-up stress affecting sleep, and high burst play/work energy' },
      hi: { core: 'सतर्क, गरिमापूर्ण, गहरी समझ रखने वाला और शांत दृढ़ निश्चयी', blind: 'अपनी भावनाएँ भीतर बंद रखना और उकसाए जाने पर रूखा बोल देना', study: 'शोध, चिकित्सा, इंजीनियरिंग, वित्त, कानून, रणनीति और प्रतियोगी परीक्षाएँ', health: 'खाने में नखरे, भीतर दबे तनाव से नींद प्रभावित होना और तेज़ ऊर्जा' },
      hl: { core: 'watchful, dignified, deeply perceptive aur quietly determined', blind: 'feelings andar band rakhna aur provoke hone par blunt bol dena', study: 'research, medicine, engineering, finance, law, strategy aur competitive exams', health: 'picky eating, andar dabe stress se neend affect hona aur high burst energy' } },
    // 8 Sagittarius
    { en: { core: 'optimistic, straightforward, curious about big ideas, and freedom-loving', blind: 'promising too much at once or speaking too bluntly without tact', study: 'higher education, law, teaching, international trade, policy, and advisory work', health: 'weight/metabolism balance later in life, liver/diet discipline, and hip/leg mobility' },
      hi: { core: 'आशावादी, स्पष्टवादी, बड़े विचारों का प्रेमी और स्वतंत्र स्वभाव वाला', blind: 'एक साथ बहुत से वादे कर लेना या बिना सोचे सीधे सच बोल देना', study: 'उच्च शिक्षा, कानून, शिक्षण, अंतरराष्ट्रीय व्यापार, नीति और परामर्श', health: 'आहार अनुशासन, सक्रिय दिनचर्या और नियमित व्यायाम की ज़रूरत' },
      hl: { core: 'optimistic, straightforward, big-ideas lover aur freedom-loving', blind: 'ek saath zyada promise karna ya bina tact ke seedha bol dena', study: 'higher education, law, teaching, international trade, policy aur advisory', health: 'diet discipline, active routine aur regular outdoor exercise ki zaroorat' } },
    // 9 Capricorn
    { en: { core: 'disciplined, responsible, patient, and built for steady long-term climbs', blind: 'carrying too much weight alone and being overly serious or guarded', study: 'administration, engineering, corporate leadership, real estate, finance, and law', health: 'joint/knee/bone care, avoiding burnout from overwork, and warm nourishing meals' },
      hi: { core: 'अनुशासित, जिम्मेदार, धैर्यवान और निरंतर ऊँचाई चढ़ने वाला', blind: 'सारा बोझ अकेले उठाना और ज़रूरत से ज़्यादा गंभीर या संकोची रहना', study: 'प्रशासन, इंजीनियरिंग, कॉर्पोरेट नेतृत्व, रियल एस्टेट, वित्त और कानून', health: 'जोड़ों व हड्डियों की देखभाल, अधिक काम की थकान से बचाव और पौष्टिक भोजन' },
      hl: { core: 'disciplined, responsible, patient aur long-term climber', blind: 'saara bojh akele uthana aur zaroorat se zyada serious rehna', study: 'administration, engineering, corporate leadership, real estate, finance aur law', health: 'joint/bone care, overwork burnout se bachav aur warm healthy meals' } },
    // 10 Aquarius
    { en: { core: 'independent, original, humanitarian, and unconventional in thinking', blind: 'emotional detachment or stubbornly sticking to unique ideas even when feedback helps', study: 'technology, innovation, research, social systems, analytics, and strategy', health: 'nervous circulation, irregular sleep schedules, and eye/screen fatigue' },
      hi: { core: 'स्वतंत्र, मौलिक सोच वाला, दूरदर्शी और भीड़ से अलग चलने वाला', blind: 'भावनात्मक दूरी बना लेना या अपने विचारों पर अड़े रहना', study: 'तकनीक, नवाचार, शोध, डेटा विश्लेषण और रणनीति', health: 'अनियमित नींद, स्क्रीन थकान और तंत्रिका तंत्र को शांत रखने की ज़रूरत' },
      hl: { core: 'independent, original, forward-thinking aur bheed se alag', blind: 'emotional detachment ya apne ideas par zidd karke ade rehna', study: 'technology, innovation, research, data analytics aur strategy', health: 'irregular sleep schedule, screen fatigue aur nervous system calm rakhna' } },
    // 11 Pisces
    { en: { core: 'empathetic, imaginative, gentle, and deeply intuitive', blind: 'absorbing other people\'s stress and delaying practical boundaries', study: 'arts, medicine/healing, counseling, design, teaching, research, and finance', health: 'feet/sleep sensitivity, hydration, and guarding against emotional exhaustion' },
      hi: { core: 'सहानुभूतिपूर्ण, कल्पनाशील, सौम्य और गहरी अंतर्ज्ञान क्षमता वाला', blind: 'दूसरों का तनाव खुद ले लेना और व्यावहारिक सीमाएँ तय करने में देरी करना', study: 'कला, चिकित्सा, परामर्श, डिज़ाइन, शिक्षण, शोध और वित्त', health: 'नींद की संवेदनशीलता, पर्याप्त पानी और भावनात्मक थकान से बचाव' },
      hl: { core: 'empathetic, imaginative, gentle aur deeply intuitive', blind: 'doosron ka stress khud le lena aur clear boundaries set karne mein delay', study: 'arts, medicine/healing, counseling, design, teaching, research aur finance', health: 'sleep sensitivity, hydration aur emotional exhaustion se bachav' } }
  ];

  const fmtDate = (d) => d.toLocaleDateString('en-GB', { month: 'short', year: 'numeric' });
  const fmtTime12 = (tob) => {
    const [h, m] = tob.split(':').map(Number);
    const ap = h >= 12 ? 'PM' : 'AM';
    const h12 = h % 12 || 12;
    return `${String(h12).padStart(2, '0')}:${String(m).padStart(2, '0')} ${ap}`;
  };
  const fmtDobPretty = (dob) => {
    const [y, m, d] = dob.split('-').map(Number);
    return new Date(y, m - 1, d).toLocaleDateString('en-GB', { day: 'numeric', month: 'long', year: 'numeric' });
  };

  function pronouns(gender) {
    return gender === 'Female'
      ? { sub: 'she', Sub: 'She', obj: 'her', pos: 'her', Pos: 'Her', ref: 'herself' }
      : { sub: 'he',  Sub: 'He',  obj: 'him', pos: 'his', Pos: 'His', ref: 'himself' };
  }

  // --- Language Renderers (Strictly Chart-Free & Jargon-Free) ---
  function renderEnglish(c) {
    const p = pronouns(c.input.gender);
    const rp = RISING_PROFILES[c.lagnaSign].en;
    const isChild = c.ageStage === 'child';
    const name = c.input.name;
    const first = name.split(' ')[0];
    const borderNote = c.borderSensitive
      ? `<strong>1. Birth-time sensitivity:</strong> ${first}'s rising boundary sits very close to a zodiac border. If ${fmtTime12(c.input.tob)} is off by <strong>6 to 7 minutes</strong>, some personality and timing details below would shift.`
      : `<strong>1. Birth-time stability:</strong> ${first}'s birth time sits solidly inside its rising zone, so even a 10–15 minute shift would not change the core personality or house structure below.`;
    const heavyText = c.peakWindow
      ? `A notable 7-year test-and-maturity cycle peaks between <strong>${c.peakWindow.label}</strong>, rewarding steady routines, sleep discipline, and patience over risky shortcuts.`
      : `The next decade emphasizes steady execution, clear daily habits, and building durable long-term skills.`;

    return `
      <div class="report-section lang-en">
        <div class="border-b-2 border-[#8c4a27] pb-4 mb-5">
          <div class="text-xs font-bold uppercase tracking-widest text-[#8c4a27] mb-1">Part I: English Edition (Pages 1–10)</div>
          <h1 class="serif-head text-2xl sm:text-3xl font-bold text-[#1e293b]">${name}: Complete Plain-English Personal Profile</h1>
          <p class="text-sm text-slate-600 mt-1">An honest, everyday-language guide to ${first}'s nature, health, learning style, behavior, future strengths, and 10-year timeline, written with zero charts, zero astrology jargon, and zero sugarcoating.</p>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 bg-[#f8f7f4] border border-[#d6d3cb] border-l-4 border-l-[#1e293b] rounded p-4 text-sm mb-5">
          <div><strong>Name:</strong> ${name}</div>
          <div><strong>Gender:</strong> ${c.input.gender}</div>
          <div><strong>Date of Birth:</strong> ${fmtDobPretty(c.input.dob)}</div>
          <div><strong>Time of Birth:</strong> ${fmtTime12(c.input.tob)}</div>
          <div><strong>Place of Birth:</strong> ${c.input.place}</div>
          <div><strong>Current Age:</strong> ${c.fullY} years, ${c.fullM} months</div>
        </div>

        <div class="callout-box">
          <div class="font-bold text-[#1e293b] mb-1">Two Honest Notes Before You Read</div>
          <div>${borderNote}</div>
          <div class="mt-1.5"><strong>2. Tendencies, not fixed fate:</strong> This report outlines natural leanings, strengths, and friction points. Daily habits, family environment, education, and health care always carry primary weight.</div>
        </div>

        <h2>1. Nature &amp; Core Personality (In Detail)</h2>
        <p>${first} has a core personality that is naturally <strong>${rp.core}</strong>. People who meet ${p.obj} casually notice ${p.pos} composed presence and observant nature, while those closest to ${p.obj} see how deeply ${p.sub} weighs fairness, respect, and personal standards.</p>
        <ul>
          <li><strong>How ${p.sub} thinks:</strong> ${p.Sub} prefers clear reasoning and real substance over empty small talk. When treated with genuine respect, ${p.sub} cooperates warmly; when pushed bluntly without explanation, quiet resistance surfaces quickly.</li>
          <li><strong>Emotional style:</strong> ${p.Sub} feels loyalty and pride strongly. Public criticism or unfair comparison stings far more than ${p.sub} usually lets on, calm, private conversation always unlocks ${p.pos} best side.</li>
          <li><strong>Honest blind spot:</strong> Watch for <em>${rp.blind}</em>, catching this habit early prevents avoidable friction at home and in ${isChild ? 'school' : 'work'}.</li>
        </ul>

        <table class="report-table">
          <thead><tr><th style="width:50%">Natural Strengths</th><th style="width:50%">Honest Blind Spots to Manage</th></tr></thead>
          <tbody>
            <tr><td>Naturally ${rp.core}; strong staying power once committed.</td><td>Tendency toward ${rp.blind}.</td></tr>
            <tr><td>Sharp eye for detail, fairness, and practical problem-solving.</td><td>Can pull back quietly or sound blunt when overtired or criticized.</td></tr>
            <tr><td>Reliable loyalty toward people who prove sincere over time.</td><td>Shortcuts rarely pay off, consistent routine outperforms luck.</td></tr>
          </tbody>
        </table>

        <h2>2. Health, Energy &amp; Daily Routine (In Detail)</h2>
        <p>${first} has solid baseline recovery power, yet ${p.pos} body responds noticeably to daily rhythm, food quality, and unspoken stress. <em>(General tendencies only, never medical diagnoses.)</em></p>
        <ul>
          <li><strong>Primary areas to watch:</strong> ${rp.health.charAt(0).toUpperCase() + rp.health.slice(1)}.</li>
          <li><strong>Sleep and nervous energy:</strong> Putting screens away 45 minutes before bed protects deep sleep and keeps next-day mood and focus steady.</li>
          <li><strong>Practical stabilizers:</strong> Predictable, warm home-cooked meals, daily outdoor movement (40–60 minutes of walking, sport, or swimming), and stress-free mealtimes make an immediate difference.</li>
        </ul>

        <h2>3. Study, Intelligence &amp; Learning Style (In Detail)</h2>
        <p>${isChild ? `Learning potential is a major asset for ${first}, provided study methods match how ${p.pos} mind actually absorbs ideas.` : `${first}'s structured, practical intellect remains one of ${p.pos} strongest professional advantages for continuous learning and strategy.`}</p>
        <ul>
          <li><strong>How ${p.sub} learns best:</strong> Concept-first understanding through clear examples, logic, diagrams, and hands-on practice rather than mindless repetition.</li>
          <li><strong>Most common trap:</strong> Rushing past small details once ${p.sub} grasps the main point, or over-analyzing when perfectionism kicks in. A calm 5-minute review habit raises results noticeably.</li>
          <li><strong>Strongest long-term domains:</strong> ${rp.study.charAt(0).toUpperCase() + rp.study.slice(1)}.</li>
        </ul>

        <h2>4. Behavior: At Home, With Parents &amp; With Others (In Detail)</h2>
        <p><strong>Toward Mother &amp; Home:</strong> Deep underlying loyalty and need for a peaceful, well-ordered home. Because home feels safest, tiredness or frustration often shows up there first, patience works far better than immediate lectures.</p>
        <p><strong>Toward Father &amp; Elders:</strong> Respects competence, fairness, and integrity, while holding an independent mind. Open discussion as equals builds lasting admiration; rigid commands trigger stubborn pushback.</p>
        <p><strong>With Friends, ${isChild ? 'Teachers &amp; Classmates' : 'Colleagues &amp; Peers'}:</strong> Selective about deep trust, prefers a small circle of genuine, reliable people over a loud crowd. Learning to soften blunt honesty with one warm sentence makes every relationship smoother.</p>

        <h2>5. Career, Money &amp; Long-Term Future</h2>
        <p>${isChild ? `<em>(Long-term adult tendencies)</em> ` : ''}Structured, high-skill fields (${rp.study}) reward ${first} far better than chaotic or purely speculative bets. Lifetime earning potential builds steadily through skill, reliability, and networks, avoiding high-leverage shortcuts or impulsive lending protects long-term savings.</p>

        <h2>6. Relationships, Marriage &amp; Adult Partnerships</h2>
        <p>In close adult partnerships, ${first} values loyalty, practical teamwork, and mutual respect over drama. Two habits keep relationships thriving: sharing stress out loud before going silent, and keeping a calm tone during disagreements.</p>

        <h2>7. Home, Property, Travel &amp; Life Away From Birthplace</h2>
        <p>Fixed assets and comfortable living tend to build steadily through disciplined income rather than overnight windfalls; always verify property paperwork thoroughly. Travel, distant-city opportunities, or cross-cultural work exposure expand ${p.pos} horizons constructively.</p>

        <h2>8. Inner Values, Core Strengths &amp; Recurring Obstacles</h2>
        <p>${first} respects truth, competence, and fairness over empty showiness. ${p.Pos} greatest edge is pairing natural intelligence with steady daily discipline; ${p.pos} main recurring obstacle is letting pride, overthinking, or blunt speech create unnecessary distance.</p>

        <h2>9. Timeline: Active Chapter &amp; Next 10 Years</h2>
        <table class="report-table">
          <thead><tr><th style="width:28%">Life Window</th><th style="width:72%">Plain-Language Outlook &amp; Focus</th></tr></thead>
          <tbody>
            <tr><td><strong>Current Chapter</strong><br>${fmtDate(c.activeDasha.start)} – ${fmtDate(c.activeDasha.end)}</td><td>Primary developmental chapter right now, emphasizes building core habits, ${isChild ? 'school confidence, and steady routines' : 'career traction, financial discipline, and calm communication'}.</td></tr>
            <tr><td><strong>Next Major Shift</strong><br>${fmtDate(c.nextDasha.start)} – ${fmtDate(c.nextDasha.end)}</td><td>A fresh multi-year chapter opens new priorities, learning curves, and expansion opportunities as long-term plans mature.</td></tr>
            <tr><td><strong>Key Pressure Watch</strong><br>${c.peakWindow ? c.peakWindow.label : 'Next 10 Years'}</td><td>${heavyText}</td></tr>
          </tbody>
        </table>

        <h2>10. Practical Everyday Habits &amp; Sources</h2>
        <ul>
          <li><strong>The 5-second speech pause:</strong> Take one slow breath before replying when annoyed, softens sharp tone immediately.</li>
          <li><strong>Daily movement &amp; regular sleep:</strong> Protects mood, digestion, and mental clarity better than any complex routine.</li>
          <li><strong>Quiet generosity &amp; respect:</strong> Treating elders, mentors, and helpers politely, and sharing books or meals with those in need, builds lasting steadiness.</li>
        </ul>
        <div class="callout-box">
          <div class="font-bold text-[#1e293b] mb-1">Sources &amp; Non-Commercial Disclosure</div>
          Computed in-browser using Sidereal Lahiri (Chitra Paksha) algorithms with 2025–2038 slow-planet transit dates grounded in Drik Panchang and Prakash Astrologer. No gemstones, paid rituals, or commercial services are recommended. For reflection and planning only, not medical, legal, or guaranteed predictive advice.
        </div>
      </div>
    `;
  }

  function renderHindi(c) {
    const rp = RISING_PROFILES[c.lagnaSign].hi;
    const isChild = c.ageStage === 'child';
    const name = c.input.name;
    const first = name.split(' ')[0];
    const borderNote = c.borderSensitive
      ? `<strong>1. जन्म समय की संवेदनशीलता:</strong> ${first} का जन्म समय एक सीमा के बहुत करीब है। यदि ${fmtTime12(c.input.tob)} में <strong>6 से 7 मिनट</strong> का अंतर हो, तो कुछ स्वभाव और समय के संकेत बदल सकते हैं।`
      : `<strong>1. जन्म समय की स्थिरता:</strong> ${first} का जन्म समय अपनी सीमा के भीतर काफी सुरक्षित है, 10–15 मिनट का अंतर होने पर भी मुख्य स्वभाव और संरचना स्थिर रहती है।`;
    const heavyText = c.peakWindow
      ? `एक महत्वपूर्ण 7-वर्षीय परीक्षा व परिपक्वता चक्र का मुख्य दबाव <strong>${c.peakWindow.label}</strong> के बीच रहेगा, इस दौरान नियमित दिनचर्या, पूरी नींद और धैर्य सबसे बड़ा सहारा बनेंगे।`
      : `अगला दशक नियमित प्रयास, साफ दिनचर्या और टिकाऊ कौशल निर्माण को पुरस्कृत करेगा।`;

    return `
      <div class="report-section lang-hi" lang="hi">
        <div class="border-b-2 border-[#8c4a27] pb-4 mb-5">
          <div class="text-xs font-bold text-[#8c4a27] mb-1">भाग II: हिन्दी संस्करण (पृष्ठ 11–20)</div>
          <h1 class="text-2xl sm:text-3xl font-bold text-[#1e293b]">${name}: सरल हिन्दी व्यक्तिगत प्रोफ़ाइल</h1>
          <p class="text-sm text-slate-600 mt-1">${first} के स्वभाव, सेहत, पढ़ाई, व्यवहार, भविष्य की ताकत और अगले 10 वर्षों की सीधी, ईमानदार और आसान भाषा में रिपोर्ट, बिना किसी कुंडली चार्ट, कठिन ज्योतिष शब्द या बढ़ा-चढ़ाकर की गई बातों के।</p>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 bg-[#f8f7f4] border border-[#d6d3cb] border-l-4 border-l-[#1e293b] rounded p-4 text-sm mb-5">
          <div><strong>नाम:</strong> ${name}</div>
          <div><strong>लिंग:</strong> ${c.input.gender === 'Female' ? 'महिला' : 'पुरुष'}</div>
          <div><strong>जन्म तिथि:</strong> ${fmtDobPretty(c.input.dob)}</div>
          <div><strong>जन्म समय:</strong> ${fmtTime12(c.input.tob)}</div>
          <div><strong>जन्म स्थान:</strong> ${c.input.place}</div>
          <div><strong>वर्तमान आयु:</strong> ${c.fullY} वर्ष, ${c.fullM} माह</div>
        </div>

        <div class="callout-box">
          <div class="font-bold text-[#1e293b] mb-1">पढ़ने से पहले दो ईमानदार बातें</div>
          <div>${borderNote}</div>
          <div class="mt-1.5"><strong>2. प्रवृत्तियाँ, तय किस्मत नहीं:</strong> यह रिपोर्ट स्वाभाविक झुकाव, ताकत और ध्यान देने योग्य चुनौतियाँ बताती है। रोज़मर्रा की आदतें, पारिवारिक माहौल, शिक्षा और स्वास्थ्य देखभाल हमेशा वास्तविक परिणाम तय करती हैं।</div>
        </div>

        <h2>1. स्वभाव और मूल व्यक्तित्व (विस्तार से)</h2>
        <p>${first} का मूल स्वभाव स्वाभाविक रूप से <strong>${rp.core}</strong> है। पहली बार मिलने वाले लोग उनकी सधी हुई समझ और संतुलन से प्रभावित होते हैं, जबकि करीब से जानने वाले देखते हैं कि वे न्याय, सम्मान और अपने मानकों को कितनी गहराई से महत्व देते हैं।</p>
        <ul>
          <li><strong>सोचने का तरीका:</strong> उन्हें खोखली बातों के बजाय साफ तर्क और ठोस तथ्य पसंद हैं। सम्मान और कारण के साथ कही बात वे आसानी से स्वीकार करते हैं; बिना वजह दबाव डालने पर वे भीतर से विरोध करते हैं।</li>
          <li><strong>भावनात्मक पक्ष:</strong> वे वफादारी और स्वाभिमान को गहराई से महसूस करते हैं। सबके सामने आलोचना या तुलना उन्हें चुभ जाती है, शांत और निजी बातचीत हमेशा उनका सबसे अच्छा रूप बाहर लाती है।</li>
          <li><strong>सुधारने योग्य आदत:</strong> <em>${rp.blind}</em> पर समय रहते ध्यान देना घर और ${isChild ? 'स्कूल' : 'कार्यस्थल'} दोनों जगह अनावश्यक तनाव बचाएगा।</li>
        </ul>

        <table class="report-table">
          <thead><tr><th style="width:50%">स्वाभाविक ताकत</th><th style="width:50%">सुधारने योग्य कमज़ोरियाँ</th></tr></thead>
          <tbody>
            <tr><td>स्वभाव से ${rp.core}; ठान लेने पर लंबे समय तक टिकने की क्षमता।</td><td>${rp.blind} की प्रवृत्ति।</td></tr>
            <tr><td>बारीकी पर पैनी नज़र, निष्पक्षता और व्यावहारिक समस्या-समाधान।</td><td>थकान या आलोचना में चुप होकर दूरी बनाना या रूखा बोल देना।</td></tr>
            <tr><td>सच्चे और भरोसेमंद लोगों के प्रति गहरी वफादारी।</td><td>शॉर्टकट से नुकसान, नियमित दिनचर्या हमेशा सबसे अच्छा फल देती है।</td></tr>
          </tbody>
        </table>

        <h2>2. सेहत, ऊर्जा और दैनिक दिनचर्या (विस्तार से)</h2>
        <p>${first} की बुनियादी रोग-प्रतिरोधक क्षमता अच्छी है, लेकिन उनका शरीर अनियमित दिनचर्या, भोजन की गुणवत्ता और मन में दबे तनाव पर जल्दी प्रतिक्रिया देता है। <em>(केवल सामान्य प्रवृत्तियाँ, चिकित्सकीय निदान नहीं।)</em></p>
        <ul>
          <li><strong>ध्यान देने योग्य क्षेत्र:</strong> ${rp.health}।</li>
          <li><strong>नींद और मानसिक शांति:</strong> सोने से 45 मिनट पहले मोबाइल/स्क्रीन बंद रखने से गहरी नींद आती है और अगले दिन मूड व ध्यान बेहतर रहता है।</li>
          <li><strong>स्वस्थ रखने वाली आदतें:</strong> तय समय पर सादा घर का भोजन, प्रतिदिन 40–60 मिनट आउटडोर खेल या तेज़ चलना, और शांत माहौल में खाना खाना तुरंत असर दिखाता है।</li>
        </ul>

        <h2>3. पढ़ाई, बुद्धि और सीखने का तरीका (विस्तार से)</h2>
        <p>${isChild ? `शिक्षा और बौद्धिक विकास ${first} की बड़ी ताकत है, बशर्ते पढ़ाने का तरीका उनकी समझ के अनुरूप हो।` : `${first} की व्यवस्थित और व्यावहारिक बुद्धि निरंतर सीखने व रणनीतिक निर्णयों में उनकी बड़ी पूँजी है।`}</p>
        <ul>
          <li><strong>सीखने का सबसे अच्छा तरीका:</strong> रट्टा मारने के बजाय उदाहरण, तर्क, चित्र और व्यावहारिक अभ्यास से गहराई से समझना।</li>
          <li><strong>बचने योग्य गलती:</strong> मुख्य बात समझते ही छोटे विवरण छोड़ देना या अधिक सोचने में समय गँवाना। अंत में 5 मिनट शांत जाँच की आदत परिणाम बहुत बेहतर बनाती है।</li>
          <li><strong>अनुकूल दीर्घकालिक क्षेत्र:</strong> ${rp.study}।</li>
        </ul>

        <h2>4. व्यवहार: घर पर, माता-पिता के साथ और दूसरों के साथ (विस्तार से)</h2>
        <p><strong>माँ और घर के प्रति:</strong> घर की शांति और परिवार के प्रति गहरा जुड़ाव। चूँकि घर सबसे सुरक्षित स्थान है, इसलिए थकान या चिड़चिड़ाहट सबसे पहले वहीं दिख सकती है, तुरंत डाँटने के बजाय धैर्य रखना ज़्यादा काम करता है।</p>
        <p><strong>पिता और बड़ों के प्रति:</strong> वे अनुभव और ईमानदारी का सम्मान करते हैं, पर अपनी स्वतंत्र राय रखते हैं। बराबरी और तर्क से बातचीत करने पर गहरा सम्मान बनता है; कठोर आदेश से ज़िद बढ़ती है।</p>
        <p><strong>दोस्तों और ${isChild ? 'शिक्षकों' : 'सहकर्मियों'} के साथ:</strong> गहरे भरोसे के मामले में चुनिंदा, भीड़ के बजाय कुछ सच्चे और भरोसेमंद साथी पसंद करते हैं। सीधी बात को विनम्र शब्दों में कहना उनके रिश्तों को बहुत सहज बनाएगा।</p>

        <h2>5. करियर, पैसा और लंबा भविष्य</h2>
        <p>${isChild ? '<em>(वयस्क जीवन की लंबी प्रवृत्तियाँ)</em> ' : ''}व्यवस्थित और कौशल-आधारित क्षेत्र (${rp.study}) उन्हें सबसे बेहतर परिणाम देते हैं। जीवन भर की आय मेहनत, भरोसे और अच्छे संपर्कों से स्थिर रूप से बढ़ती है, जोखिम भरे शॉर्टकट या बिना सोचे उधार से बचना बचत को सुरक्षित रखता है।</p>

        <h2>6. रिश्ते, विवाह और वयस्क साझेदारी</h2>
        <p>करीबी रिश्तों और साझेदारी में ${first} दिखावे से ज़्यादा वफादारी, व्यावहारिक सहयोग और आपसी सम्मान को महत्व देते हैं। चिंता के समय चुप होने के बजाय खुलकर बात करना और मतभेद में शांत लहज़ा रखना रिश्तों की सबसे बड़ी कुंजी है।</p>

        <h2>7. घर, संपत्ति, यात्रा और जन्मस्थान से दूर जीवन</h2>
        <p>घर और स्थायी संपत्ति नियमित आय व संयमित बचत से मज़बूती से बनती है; संपत्ति के कागज़ात हमेशा दो बार जाँचें। यात्रा, दूसरे शहर में शिक्षा या बाहरी बाज़ारों से जुड़ाव उनके अनुभव व अवसरों को बढ़ाता है।</p>

        <h2>8. आंतरिक मूल्य, मुख्य ताकत और चुनौतियाँ</h2>
        <p>${first} खोखले दिखावे से ज़्यादा सच्चाई, योग्यता और न्याय का सम्मान करते हैं। स्वाभाविक बुद्धि को नियमित अनुशासन से जोड़ना उनकी सबसे बड़ी ताकत है, जबकि स्वाभिमान, ज़्यादा सोचना या रूखी भाषा से बचना उनकी मुख्य साधना रहेगी।</p>

        <h2>9. समय-रेखा: वर्तमान अध्याय और अगले 10 वर्ष</h2>
        <table class="report-table">
          <thead><tr><th style="width:28%">समय अवधि</th><th style="width:72%">आसान भाषा में मार्गदर्शन</th></tr></thead>
          <tbody>
            <tr><td><strong>वर्तमान अध्याय</strong><br>${fmtDate(c.activeDasha.start)} – ${fmtDate(c.activeDasha.end)}</td><td>यह वर्तमान मुख्य विकास दौर है, ${isChild ? 'पढ़ाई की नींव, आत्मविश्वास और नियमित आदतें पक्की करने का समय।' : 'करियर गति, आर्थिक अनुशासन और शांत संवाद मज़बूत करने का समय।'}</td></tr>
            <tr><td><strong>अगला बड़ा मोड़</strong><br>${fmtDate(c.nextDasha.start)} – ${fmtDate(c.nextDasha.end)}</td><td>नया बहु-वर्षीय अध्याय नई प्राथमिकताएँ, सीखने के अवसर और दीर्घकालिक विस्तार लेकर आएगा।</td></tr>
            <tr><td><strong>दबाव का ध्यान बिंदु</strong><br>${c.peakWindow ? c.peakWindow.label : 'अगले 10 वर्ष'}</td><td>${heavyText}</td></tr>
          </tbody>
        </table>

        <h2>10. रोज़मर्रा की व्यावहारिक आदतें और स्रोत</h2>
        <ul>
          <li><strong>5 सेकंड रुककर बोलें:</strong> नाराज़गी में एक गहरी साँस लेकर जवाब देना रिश्तों और सम्मान दोनों की रक्षा करता है।</li>
          <li><strong>रोज़ व्यायाम और पूरी नींद:</strong> मूड, पाचन और एकाग्रता को किसी भी जटिल उपाय से बेहतर सँभालती है।</li>
          <li><strong>शांत सेवा और सम्मान:</strong> बड़ों, गुरुजनों व सहायकों के प्रति विनम्रता और ज़रूरतमंदों को किताबें या भोजन साझा करना मन को स्थिर रखता है।</li>
        </ul>
        <div class="callout-box">
          <div class="font-bold text-[#1e293b] mb-1">स्रोत और गैर-व्यावसायिक सूचना</div>
          यह रिपोर्ट ब्राउज़र में सत्यापित लाहिड़ी अयनमांश गणनाओं और 2025–2038 गोचर समय-सारिणी (Drik Panchang व Prakash Astrologer) के आधार पर तैयार की गई है। इसमें कोई रत्न, महँगी पूजा या व्यावसायिक सलाह शामिल नहीं है।
        </div>
      </div>
    `;
  }

  function renderHinglish(c) {
    const rp = RISING_PROFILES[c.lagnaSign].hl;
    const isChild = c.ageStage === 'child';
    const name = c.input.name;
    const first = name.split(' ')[0];
    const borderNote = c.borderSensitive
      ? `<strong>1. Birth time ki sensitivity:</strong> ${first} ka rising time ek border ke bilkul paas hai. Agar ${fmtTime12(c.input.tob)} mein <strong>6 se 7 minute</strong> ka farq ho, toh personality aur timing ki kuch baatein shift ho sakti hain.`
      : `<strong>1. Birth time ki stability:</strong> ${first} ka birth time apne zone ke andar kaafi solid hai, 10–15 minute ka farq hone par bhi core personality aur structure nahi badalta.`;
    const heavyText = c.peakWindow
      ? `Ek important 7-saal ka test-and-maturity cycle <strong>${c.peakWindow.label}</strong> ke beech peak par rahega, is dauran fixed routine, poori neend aur patience sabse bada sahara banenge.`
      : `Agla 10-saal ka daur steady effort, clear daily habits aur durable skills build karne ko reward karega.`;

    return `
      <div class="report-section lang-hinglish">
        <div class="border-b-2 border-[#8c4a27] pb-4 mb-5">
          <div class="text-xs font-bold uppercase tracking-widest text-[#8c4a27] mb-1">Part III: Hinglish Edition (Pages 21–30)</div>
          <h1 class="serif-head text-2xl sm:text-3xl font-bold text-[#1e293b]">${name}: Asaan Hinglish Personal Profile</h1>
          <p class="text-sm text-slate-600 mt-1">${first} ka nature, health, padhai, behavior, future strengths aur agle 10 saal ka timeline bilkul seedhi aur normal roz-marra ki bhasha mein, bina kisi chart, mushkil astrology words ya sugarcoating ke.</p>
        </div>

        <div class="grid grid-cols-1 sm:grid-cols-2 gap-2 bg-[#f8f7f4] border border-[#d6d3cb] border-l-4 border-l-[#1e293b] rounded p-4 text-sm mb-5">
          <div><strong>Naam:</strong> ${name}</div>
          <div><strong>Gender:</strong> ${c.input.gender}</div>
          <div><strong>Date of Birth:</strong> ${fmtDobPretty(c.input.dob)}</div>
          <div><strong>Time of Birth:</strong> ${fmtTime12(c.input.tob)}</div>
          <div><strong>Place of Birth:</strong> ${c.input.place}</div>
          <div><strong>Current Age:</strong> ${c.fullY} saal, ${c.fullM} mahine</div>
        </div>

        <div class="callout-box">
          <div class="font-bold text-[#1e293b] mb-1">Padhne Se Pehle Do Seedhi Aur Imaandar Baatein</div>
          <div>${borderNote}</div>
          <div class="mt-1.5"><strong>2. Tendencies hain, pakki kismat nahi:</strong> Yeh report sirf natural nature, strengths aur dhyaan dene wali habits dikhati hai. Daily routine, family support, education aur health care hamesha asli result tay karte hain.</div>
        </div>

        <h2>1. Nature Aur Core Personality (Detail Mein)</h2>
        <p>${first} ka core nature naturally <strong>${rp.core}</strong> hai. Pehli baar milne wale log unki composed presence aur samajh se impress hote hain, jabki ghar ke log jaante hain ki woh fairness, self-respect aur apne standards ko kitna deeply value karte hain.</p>
        <ul>
          <li><strong>Sochne ka tarika:</strong> Unhe khokhli baaton ke bajay clear logic aur real substance pasand hai. Respect aur reason ke saath kahi baat woh aasani se maante hain; bina wajah strict order chalane par andar se resistance aati hai.</li>
          <li><strong>Emotional style:</strong> Woh loyalty aur pride gehrai se feel karte hain. Sabke saamne daantna ya compare karna unhe chubh jaata hai, akele mein shaant baat hamesha unka best side bahar laati hai.</li>
          <li><strong>Sudharne wali habit:</strong> <em>${rp.blind}</em> par dhyaan rakhna ghar aur ${isChild ? 'school' : 'workplace'} dono jagah bekaar ki friction rokega.</li>
        </ul>

        <table class="report-table">
          <thead><tr><th style="width:50%">Asli Natural Strengths</th><th style="width:50%">Sudharne Wali Aadatein</th></tr></thead>
          <tbody>
            <tr><td>Naturally ${rp.core}; ek baar thaan lein toh lambe time tak tikte hain.</td><td>${rp.blind} ki tendency.</td></tr>
            <tr><td>Detail par tez nazar, fairness aur practical problem-solving.</td><td>Thakan ya criticism mein chup hokar door jaana ya blunt bol dena.</td></tr>
            <tr><td>Sachche aur reliable logon ke liye gehri loyalty.</td><td>Shortcuts fail hote hain, steady daily routine hamesha jeetti hai.</td></tr>
          </tbody>
        </table>

        <h2>2. Health, Energy Aur Daily Routine (Detail Mein)</h2>
        <p>${first} ki basic recovery power achhi hai, par unki body daily rhythm, khane ki quality aur andar dabe stress par jaldi react karti hai. <em>(Sirf general tendencies, medical diagnosis nahi.)</em></p>
        <ul>
          <li><strong>Dhyaan dene wale areas:</strong> ${rp.health}.</li>
          <li><strong>Neend aur mental calm:</strong> Sone se 45 minute pehle screens band rakhna gehri neend aur next-day focus ke liye bahut zaroori hai.</li>
          <li><strong>Simple health stabilizers:</strong> Fixed time par sada ghar ka khana, roz 40–60 minute outdoor walk/sport/swimming, aur bina stress ke mealtimes turant farq laate hain.</li>
        </ul>

        <h2>3. Study, Intelligence Aur Learning Style (Detail Mein)</h2>
        <p>${isChild ? `Padhai aur dimagi capability ${first} ka bada strong point hai, bas padhane ka tarika unke learning style se match hona chahiye.` : `${first} ka structured aur practical dimag continuous learning aur strategy mein unka sabse bada plus point hai.`}</p>
        <ul>
          <li><strong>Best learning style:</strong> Ratta maarne ke bajay real-life examples, logic, diagrams aur hands-on practice se samajhna.</li>
          <li><strong>Common trap:</strong> Main idea samajhte hi chhoti details miss karna ya over-analysis mein atakna. Last 5-minute calm review habit results ko kaafi upar le jaati hai.</li>
          <li><strong>Best long-term fields:</strong> ${rp.study}.</li>
        </ul>

        <h2>4. Behavior: Ghar Par, Parents Ke Saath Aur Doosron Ke Saath (Detail Mein)</h2>
        <p><strong>Mummy Aur Ghar Ke Saath:</strong> Ghar ki shaanti aur family ke liye gehra lagaav. Kyunki ghar sabse safe lagta hai, thakan ya chidchidapan sabse pehle wahin dikh sakta hai, turant lecture ke bajay thoda patience zyada kaam karta hai.</p>
        <p><strong>Papa Aur Badon Ke Saath:</strong> Woh experience aur honesty ki izzat karte hain, par apni independent soch rakhte hain. Respectful discussion se lifelong bond banta hai; strict orders se zidd badhti hai.</p>
        <p><strong>Friends Aur ${isChild ? 'Teachers' : 'Colleagues'} Ke Saath:</strong> Close trust mein selective, bheed ke bajay 2–3 loyal log pasand karte hain. Seedhi baat ko polite tone mein rakhna har rishte ko smooth banata hai.</p>

        <h2>5. Career, Paisa Aur Long-Term Future</h2>
        <p>${isChild ? '<em>(Bade hone ke baad ke long-term tendencies)</em> ' : ''}Structured aur high-skill fields (${rp.study}) unhe best growth dete hain. Lifetime income mehnat, reliability aur networks se steadily badhti hai, high-risk shortcuts ya bina paperwork udhaar se bachna wealth ko safe rakhta hai.</p>

        <h2>6. Relationships, Shaadi Aur Adult Partnerships</h2>
        <p>Close adult rishton mein ${first} dikhawe se zyada loyalty, practical teamwork aur mutual respect ko value karte hain. Stress ke time chup hone ke bajay khulkar baat karna aur disagreement mein narm tone rakhna sabse badi key hai.</p>

        <h2>7. Ghar, Property, Travel Aur Birthplace Se Door Life</h2>
        <p>Ghar aur fixed assets steady income aur disciplined saving se mazbooti se bante hain; property papers hamesha do baar check karein. Travel, doosre shehar mein padhai ya outstation/international exposure unke horizons ko expand karta hai.</p>

        <h2>8. Inner Values, Core Strengths Aur Challenges</h2>
        <p>${first} khokhle show-off ke bajay sachai, competence aur fairness ki izzat karte hain. Natural intelligence ko daily discipline ke saath jodna unki sabse badi taqat hai, jabki pride, overthinking aur blunt speech ko manage karna main focus rahega.</p>

        <h2>9. Timeline: Active Chapter Aur Agle 10 Saal</h2>
        <table class="report-table">
          <thead><tr><th style="width:28%">Time Window</th><th style="width:72%">Asaan Bhasha Mein Outlook</th></tr></thead>
          <tbody>
            <tr><td><strong>Current Chapter</strong><br>${fmtDate(c.activeDasha.start)} – ${fmtDate(c.activeDasha.end)}</td><td>Abhi ka main developmental daur, ${isChild ? 'school confidence, reading aur daily routine strong banane ka time.' : 'career momentum, financial discipline aur calm communication build karne ka time.'}</td></tr>
            <tr><td><strong>Next Major Shift</strong><br>${fmtDate(c.nextDasha.start)} – ${fmtDate(c.nextDasha.end)}</td><td>Naya multi-year chapter nayi priorities, learning curves aur growth opportunities lekar aayega.</td></tr>
            <tr><td><strong>Pressure Watch</strong><br>${c.peakWindow ? c.peakWindow.label : 'Agle 10 Saal'}</td><td>${heavyText}</td></tr>
          </tbody>
        </table>

        <h2>10. Roz-Marra Ki Practical Habits Aur Sources</h2>
        <ul>
          <li><strong>5-second speech pause:</strong> Narazgi mein ek gehri saans lekar reply karna ghar aur kaam dono ki shaanti bachata hai.</li>
          <li><strong>Daily sport &amp; regular sleep:</strong> Mood, digestion aur focus ko kisi bhi mehenge upay se zyada improve karta hai.</li>
          <li><strong>Chhoti madad aur respect:</strong> Badon, mentors aur helpers se politely baat karna aur zarooratmand bachchon ko books/food share karna mann ko shaant rakhta hai.</li>
        </ul>
        <div class="callout-box">
          <div class="font-bold text-[#1e293b] mb-1">Sources Aur Non-Commercial Note</div>
          Yeh report browser mein Sidereal Lahiri calculations aur 2025–2038 transit timelines (Drik Panchang &amp; Prakash Astrologer) par based hai. Ismein koi gemstone, paid puja ya commercial service recommend nahi ki gayi hai.
        </div>
      </div>
    `;
  }

  const REPORT_CSS = "\n:root{--ink:#1e293b;--accent:#8c4a27;--paper:#f8f7f4;--border:#d6d3cb}\nhtml,body{margin:0;padding:0}\nbody{font-family:Inter,-apple-system,BlinkMacSystemFont,'Noto Sans Devanagari',sans-serif;background:#fff;color:#1f2937;line-height:1.65;padding:8px 4px 32px}\n.serif-head{font-family:Georgia,'Noto Serif Devanagari','Times New Roman',serif}\n.lang-hi{font-family:'Noto Sans Devanagari',Inter,sans-serif;line-height:1.85;letter-spacing:0}\n.lang-hi h1,.lang-hi h2,.lang-hi h3{font-family:'Noto Serif Devanagari','Noto Sans Devanagari',Georgia,serif;letter-spacing:0}\n.report-section h2{font-family:Georgia,'Noto Serif Devanagari',serif;font-size:1.3rem;font-weight:700;color:var(--ink);border-bottom:2px solid var(--accent);padding-bottom:.35rem;margin-top:1.75rem;margin-bottom:.75rem}\n.report-section h3{font-family:Georgia,'Noto Serif Devanagari',serif;font-size:1.05rem;font-weight:700;color:var(--ink);margin-top:1.15rem;margin-bottom:.45rem}\n.report-section p{margin-bottom:.75rem;line-height:1.68}\n.report-section ul{list-style:disc;padding-left:1.35rem;margin-bottom:.9rem}\n.report-section li{margin-bottom:.45rem;line-height:1.62}\n.report-table{width:100%;border-collapse:collapse;margin:.85rem 0 1.1rem;font-size:.92rem}\n.report-table th{background:var(--ink);color:#fff;text-align:left;padding:.55rem .7rem;font-weight:600}\n.report-table td{padding:.55rem .7rem;border-bottom:1px solid var(--border);vertical-align:top}\n.report-table tbody tr:nth-child(even){background:var(--paper)}\n.callout-box{background:var(--paper);border-left:4px solid var(--accent);border-radius:4px;padding:.85rem 1rem;margin:1rem 0;font-size:.95rem;line-height:1.6}\n.part-divider{border-top:3px double var(--border);margin-top:2.5rem;padding-top:2rem}\n.font-bold{font-weight:700}\n.mb-1{margin-bottom:.25rem}\n.mb-5{margin-bottom:1.25rem}\n.text-sm{font-size:.875rem;line-height:1.5}\n.text-xs{font-size:.75rem;line-height:1.4}\n.text-2xl{font-size:1.5rem;line-height:1.3}\n.sm\\\\:text-3xl{font-size:1.5rem;line-height:1.3}\n@media (min-width:640px){.sm\\\\:text-3xl{font-size:1.875rem}.sm\\\\:grid-cols-2{grid-template-columns:1fr 1fr}}\n.text-\\\\[\\\\#1e293b\\\\],.text-\\\\[\\#1e293b\\\\]{color:#1e293b}\n.text-\\\\[\\\\#8c4a27\\\\],.text-\\\\[\\#8c4a27\\\\]{color:#8c4a27}\n.text-slate-600{color:#475569}\n.mt-1{margin-top:.25rem}\n.mt-1\\\\.5{margin-top:.375rem}\n.pb-4{padding-bottom:1rem}\n.p-4{padding:1rem}\n.grid{display:grid}\n.grid-cols-1{grid-template-columns:1fr}\n.gap-2{gap:.5rem}\n.bg-\\\\[\\\\#f8f7f4\\\\],.bg-\\\\[\\#f8f7f4\\\\]{background:#f8f7f4}\n.border{border:1px solid var(--border)}\n.border-\\\\[\\\\#d6d3cb\\\\],.border-\\\\[\\#d6d3cb\\\\]{border-color:#d6d3cb}\n.border-b-2{border-bottom-width:2px;border-bottom-style:solid}\n.border-\\\\[\\\\#8c4a27\\\\],.border-\\\\[\\#8c4a27\\\\]{border-color:#8c4a27}\n.border-l-4{border-left-width:4px;border-left-style:solid}\n.border-l-\\\\[\\\\#1e293b\\\\],.border-l-\\\\[\\#1e293b\\\\]{border-left-color:#1e293b}\n.rounded{border-radius:4px}\n.uppercase{text-transform:uppercase}\n.tracking-widest{letter-spacing:.1em}\n.print-page-break{page-break-before:always;break-before:page}\n@media print{\n  @page{size:A4 portrait;margin:16mm 16mm 20mm;@bottom-center{content:'Page ' counter(page);font-size:9pt;color:#64748b}}\n  @page :first{@bottom-center{content:none}}\n  body{background:#fff;padding:0}\n  .print-page-break{page-break-before:always;break-before:page}\n  h1,h2,h3{break-after:avoid;page-break-after:avoid}\n  .callout-box,tr,table{break-inside:avoid;page-break-inside:avoid}\n}\n";

  // Layout fixes: left-aligned, readable line length, safe wrapping, no sideways scroll.
  const FIX_CSS = "\n*,*::before,*::after{box-sizing:border-box}\nhtml{-webkit-text-size-adjust:100%;text-size-adjust:100%}\nbody{max-width:44rem;margin:0 auto;padding:68px 18px 48px;font-size:16px;line-height:1.7;text-align:left;overflow-wrap:anywhere;word-break:normal;hyphens:manual;overflow-x:hidden}\nbody *{max-width:100%;text-align:left;overflow-wrap:anywhere;word-break:normal;letter-spacing:normal}\n.text-xs{letter-spacing:.06em}\nh1,h2,h3{line-height:1.3}\nh1.serif-head{font-size:1.6rem}\n.report-section h2{font-size:1.2rem}\n.report-table{table-layout:fixed;width:100%}\n.report-table th,.report-table td{overflow-wrap:anywhere;hyphens:manual}\n.lang-hi{line-height:1.9}\nimg,svg,table{max-width:100%}\n@media (max-width:480px){body{padding:64px 14px 40px;font-size:15.5px}.report-table{font-size:.86rem}.report-table th,.report-table td{padding:.5rem .45rem}h1.serif-head{font-size:1.4rem}.report-section h2{font-size:1.1rem}}\n@media print{body{max-width:none;padding:0;font-size:11pt;overflow:visible}}\n";

  function htmlFor(computed, lang) {
    const en = renderEnglish(computed);
    const hi = renderHindi(computed);
    const hl = renderHinglish(computed);
    if (lang === 'hi') return hi;
    if (lang === 'en') return en;
    return en + '<div class="part-divider print-page-break">' + hi + '</div>'
         + '<div class="part-divider print-page-break">' + hl + '</div>';
  }

  function build(input, lang) {
    if (!input || !input.dob || !input.tob) throw new Error('Missing birth details');
    const computed = computeChart(input);
    const body = htmlFor(computed, lang || 'en');
    const title = (input.name || 'Profile') + ' - Simple report';
    return '<!DOCTYPE html><html lang="' + ((lang === 'hi') ? 'hi' : 'en') + '"><head><meta charset="utf-8">'
      + '<meta name="viewport" content="width=device-width, initial-scale=1">'
      + '<title>' + title.replace(/</g, '') + '</title>'
      + '<style>' + REPORT_CSS + FIX_CSS + '</style></head><body>' + body + '</body></html>';
  }

  global.KV3G1 = Object.assign(global.KV3G1 || {}, { build: build, computeChart: computeChart, fullLoaded: true });
})(typeof globalThis !== 'undefined' ? globalThis : this);
