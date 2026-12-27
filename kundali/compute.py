"""Per-request computation: PyJHora strengths/ashtakavarga + exact transit ingress lists.
Nothing is stored; every value is computed in memory for the request and discarded."""
from .log import skipped as _skipped
import datetime as dt, os, sys, types, io, contextlib
_HERE=os.path.dirname(os.path.abspath(__file__))
_VENDOR=os.path.join(os.path.dirname(_HERE),'vendor')
if os.path.isdir(_VENDOR) and _VENDOR not in sys.path: sys.path.insert(0,_VENDOR)
# jhora imports these at module level but our code paths never call them; stub only if absent
for _m in ('geocoder','timezonefinder','geopy','geopy.geocoders'):
    try: __import__(_m)
    except Exception:
        _skipped()
        mod=types.ModuleType(_m)
        if _m=='timezonefinder':
            class TimezoneFinder:  # noqa
                def __init__(s,*a,**k): pass
                def timezone_at(s,*a,**k): return None
            mod.TimezoneFinder=TimezoneFinder
        if _m=='geopy.geocoders':
            class Nominatim:  # noqa
                def __init__(s,*a,**k): pass
            mod.Nominatim=Nominatim
        sys.modules[_m]=mod
import swisseph as swe
from .engine import Chart
_J=None
def _jhora():
    global _J
    if _J is None:
        # redirect_stdout swaps the process-wide sys.stdout, so load under the shared calculation lock:
        # concurrent requests (including sav_of in the life book) then never see or restore each other's stdout.
        from .engine import CALC_LOCK
        with CALC_LOCK:
            if _J is None:
                with contextlib.redirect_stdout(io.StringIO()):
                    from jhora.panchanga import drik
                    from jhora import utils
                    from jhora.horoscope.chart import charts, strength, ashtakavarga
                _J=(drik,utils,charts,strength,ashtakavarga)
    return _J
def pyjhora_data(Y,M,D,h,mi,s,tz,lat,lon,opts=None):
    from .v7.tech import AYANAMSA_JH, norm_calc
    from .engine import CALC_LOCK, configure_ephemeris
    opts = norm_calc(opts)
    with CALC_LOCK:
        drik = _jhora()[0]
        from jhora import const
        old_mode = const._DEFAULT_AYANAMSA_MODE
        old_nodes = const._use_true_nodes_for_rahu_ketu
        def apply(mode, true_nodes):
            const.set_node_mode(true_nodes)
            drik.set_planet_list(set_rahu_ketu_as_true_nodes=true_nodes)
            drik.set_ayanamsa_mode(mode)
        try:
            apply(AYANAMSA_JH[opts["ayanamsa"]], opts["node"] == "true")
            return _pyjhora_data(Y,M,D,h,mi,s,tz,lat,lon)
        finally:
            apply(old_mode, old_nodes)
            configure_ephemeris()

def _pyjhora_data(Y,M,D,h,mi,s,tz,lat,lon):
    drik,utils,charts,strength,ashtakavarga=_jhora()
    with contextlib.redirect_stdout(io.StringIO()):
        utils.set_language('en')
        place=drik.Place('X',lat,lon,tz)
        jd=swe.julday(Y,M,D,h+mi/60+s/3600)
        R={}
        pp=charts.rasi_chart(jd,place); R['rasi']=[[str(p),list(v)] for p,v in pp]
        sb=strength.shad_bala(jd,place); R['shadbala']=dict(zip(['sthana','kaala','dig','cheshta','naisargika','drik','total','rupa','ratio'],sb))
        bb=strength.bhava_bala(jd,place); R['bhavabala']=dict(zip(['total','rupa','ratio'],bb))
        h2p=utils.get_house_planet_list_from_planet_positions(pp)
        av=ashtakavarga.get_ashtaka_varga(h2p); R['bav']=av[0]; R['sav']=av[1]
    # normalise numpy types
    def plain(x):
        if isinstance(x,dict): return {k:plain(v) for k,v in x.items()}
        if isinstance(x,(list,tuple)): return [plain(v) for v in x]
        item = getattr(x, "item", None)   # numpy numbers become plain Python numbers; everything else stays
        return item() if callable(item) else x
    return plain(R)
TR_END=dt.datetime(2084,6,30)
def transits(c,now):
    iso=lambda L:[(w.isoformat(),s0,s1) for w,s0,s1 in L]
    tr={}
    for nm in ('Saturn','Jupiter','Rahu'):
        tr[nm]=iso(c.ingresses(nm,c.local,TR_END))
    tr['Ketu']=[(w,(a+6)%12,(b+6)%12) for w,a,b in tr['Rahu']]
    tr['Mars']=iso(c.ingresses('Mars',now-dt.timedelta(days=300),now+dt.timedelta(days=5*366)))
    tr['Jupiter_past']=[]
    return tr
WAR_IST=(dt.date(1942,9,1),dt.date(1945,10,15))   # India ran clocks at UTC+6:30 (war time) in this window
def make_chart(name,Y,M,D,h,mi,s,tz,lat,lon,place,node='mean'):
    c=Chart(name,(Y,M,D,h,mi,s),tz,lat,lon,place,node=node)
    # show the war-time clock shift that the time zone already applies, so the birth block is honest about it
    if WAR_IST[0]<=dt.date(Y,M,D)<=WAR_IST[1] and abs(tz-6.5)<1e-6:
        c.war_corr='01:00:00'
    return c
