/* kundali.lifebook on-device saved birth profiles.
   Storage helpers only: no network, no cookies, no server. This file is copied
   verbatim into a script block in web/index.html; keep the two identical.
   Node tests load this file directly. */
(function (root) {
  var KEY = "kv3_saved_profiles";
  var UNLOCK_KEY = "kv3_unlocks";
  var MAX = 20;
  var LABEL_MAX = 80;

  function safeParse(storage, key, fallback) {
    try {
      var raw = storage.getItem(key);
      if (!raw) return fallback;
      var v = JSON.parse(raw);
      return v == null ? fallback : v;
    } catch (e) {
      return fallback;
    }
  }

  function uid() {
    return "p_" + Date.now().toString(36) + "_" + Math.random().toString(36).slice(2, 8);
  }

  function cleanPlace(pl) {
    if (!pl || typeof pl !== "object") return null;
    var lat = Number(pl.lat), lon = Number(pl.lon);
    if (!isFinite(lat) || !isFinite(lon) || Math.abs(lat) > 90 || Math.abs(lon) > 180) return null;
    var o = { name: String(pl.name || pl.place || "").trim().slice(0, 120), lat: lat, lon: lon };
    if (pl.tz_name) o.tz_name = String(pl.tz_name).trim().slice(0, 80);
    if (pl.tz != null && pl.tz !== "" && isFinite(Number(pl.tz))) o.tz = Number(pl.tz);
    if (pl.country) o.country = String(pl.country).trim().slice(0, 80);
    if (pl.admin1) o.admin1 = String(pl.admin1).trim().slice(0, 80);
    if (pl.place_hi) o.place_hi = String(pl.place_hi).trim().slice(0, 120);
    if (!o.name) o.name = "Birthplace";
    return o;
  }

  function cleanPerson(p, withSure) {
    if (!p || typeof p !== "object") return null;
    var name = String(p.name || "").trim().slice(0, LABEL_MAX);
    var date = String(p.date || "").trim();
    var time = String(p.time || "").trim();
    var gender = p.gender === "F" ? "F" : (p.gender === "M" ? "M" : "");
    if (!name || !date || !time || !gender) return null;
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) return null;
    if (!/^\d{2}:\d{2}(:\d{2})?$/.test(time)) return null;
    var place = cleanPlace(p.place) || cleanPlace(p);
    if (!place) return null;
    var o = { name: name, gender: gender, date: date, time: time, place: place };
    if (withSure) {
      o.time_sure = !!p.time_sure;
      var t = new Date(), adult = date <= [String(t.getFullYear() - 18).padStart(4, "0"), String(t.getMonth() + 1).padStart(2, "0"), String(t.getDate()).padStart(2, "0")].join("-");
      var status = p.marital_status;
      if (adult && ["unmarried","married","separated","divorced","widowed"].includes(status)) o.marital_status = status;
    }
    if (p.manual) o.manual = true;
    if (p.clock === "calcutta" || p.clock === "bombay") o.clock = p.clock;
    if (p.called) o.called = String(p.called).slice(0, 40);
    if (p.name_hi) o.name_hi = String(p.name_hi).slice(0, 80);
    if (p.fold === 0 || p.fold === 1) o.fold = p.fold;
    return o;
  }

  function fingerprint(rec) {
    var p = rec.partner;
    function identity(x) {
      return x && [x.name, x.date, x.time, x.gender, x.fold, x.clock,
                   x.place.tz_name, x.place.tz];
    }
    return JSON.stringify([identity(rec), identity(p)]);
  }

  function normalize(rec, keepId) {
    var core = cleanPerson(rec, true);
    if (!core) return null;
    var id = keepId && typeof rec.id === "string" && /^p_[A-Za-z0-9_]+$/.test(rec.id) ? rec.id : uid();
    var out = {
      id: id,
      label: String(rec.label || core.name).trim().slice(0, LABEL_MAX) || core.name,
      savedAt: Number(rec.savedAt) > 0 ? Number(rec.savedAt) : Date.now(),
      name: core.name,
      gender: core.gender,
      date: core.date,
      time: core.time,
      time_sure: !!core.time_sure,
      place: core.place,
      manual: !!rec.manual
    };
    for (var field of ["clock", "called", "name_hi", "fold", "marital_status"]) {
      if (core[field] != null) out[field] = core[field];
    }
    if (rec.partner) {
      var pr = cleanPerson(rec.partner, false);
      if (pr) out.partner = pr;
    }
    return out;
  }

  function create(storage) {
    function read() {
      if (!storage) return [];
      var data = safeParse(storage, KEY, null);
      var list = [];
      if (Array.isArray(data)) list = data;
      else if (data && Array.isArray(data.profiles)) list = data.profiles;
      var out = [];
      for (var i = 0; i < list.length; i++) {
        var n = normalize(list[i], true);
        if (n) out.push(n);
      }
      return out;
    }
    function write(list) {
      if (!storage) return false;
      try {
        storage.setItem(KEY, JSON.stringify({ v: 1, profiles: list.slice() }));
        return true;
      } catch (e) {
        return false;
      }
    }
    function cap(list, keepId) {
      if (list.length <= MAX) return list;
      var dec = list.map(function (p, i) { return { p: p, i: i }; });
      dec.sort(function (a, b) {
        if (a.p.id === keepId && b.p.id !== keepId) return 1;
        if (b.p.id === keepId && a.p.id !== keepId) return -1;
        var da = a.p.savedAt || 0, db = b.p.savedAt || 0;
        if (da !== db) return da - db;
        return a.i - b.i;
      });
      return dec.slice(dec.length - MAX).map(function (x) { return x.p; });
    }
    return {
      key: KEY,
      unlockKey: UNLOCK_KEY,
      max: MAX,
      list: function () {
        return read().sort(function (a, b) { return (b.savedAt || 0) - (a.savedAt || 0); });
      },
      get: function (id) {
        var list = read();
        for (var i = 0; i < list.length; i++) if (list[i].id === id) return list[i];
        return null;
      },
      upsert: function (rec) {
        var list = read();
        var cur = normalize(rec, !!rec.id);
        if (!cur) return { ok: false, error: "invalid" };
        cur.savedAt = Date.now();
        var idx = -1;
        if (rec.id) {
          for (var i = 0; i < list.length; i++) if (list[i].id === rec.id) { idx = i; break; }
        }
        if (idx < 0) {
          var fp = fingerprint(cur);
          for (var j = 0; j < list.length; j++) if (fingerprint(list[j]) === fp) { idx = j; break; }
        }
        if (idx >= 0) {
          cur.id = list[idx].id;
          if (!rec.label) cur.label = list[idx].label;
          list[idx] = cur;
        } else {
          list.push(cur);
        }
        list = cap(list, cur.id);
        if (!write(list)) return { ok: false, error: "storage" };
        return { ok: true, profile: cur };
      },
      rename: function (id, label) {
        var list = read();
        label = String(label || "").trim().slice(0, LABEL_MAX);
        if (!label) return { ok: false, error: "invalid" };
        for (var i = 0; i < list.length; i++) if (list[i].id === id) {
          list[i].label = label;
          if (!write(list)) return { ok: false, error: "storage" };
          return { ok: true, profile: list[i] };
        }
        return { ok: false, error: "missing" };
      },
      remove: function (id) {
        var before = read();
        var list = before.filter(function (p) { return p.id !== id; });
        if (list.length === before.length) return { ok: false, error: "missing" };
        if (!write(list)) return { ok: false, error: "storage" };
        return { ok: true };
      },
      clearAll: function () {
        if (!storage) return false;
        try { storage.removeItem(KEY); return true; } catch (e) { return false; }
      },
      listUnlocks: function (nowSec) {
        if (nowSec == null) nowSec = Date.now() / 1000;
        var a = safeParse(storage, UNLOCK_KEY, []);
        if (!Array.isArray(a)) return [];
        var out = [];
        for (var i = 0; i < a.length; i++) {
          var x = a[i];
          if (!x || !x.t || !(x.exp > nowSec + 60)) continue;
          out.push({ t: x.t, exp: x.exp, label: x.label ? String(x.label).slice(0, LABEL_MAX) : "" });
        }
        return out;
      }
    };
  }

  var api = { create: create, KEY: KEY, UNLOCK_KEY: UNLOCK_KEY, MAX: MAX, LABEL_MAX: LABEL_MAX };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  root.KV3Saved = api;
})(typeof globalThis !== "undefined" ? globalThis : this);
