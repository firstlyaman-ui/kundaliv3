/* Node tests for on-device saved birth profiles.
   Run: node tests/test_saved_profiles.js */
"use strict";
const assert = require("assert");
const path = require("path");
const api = require("../web/saved_profiles.js");

let fails = 0;
function check(name, fn) {
  try { fn(); console.log("PASS " + name); }
  catch (e) { fails++; console.log("FAIL " + name + " · " + (e.message || e)); }
}

function mem() {
  const m = Object.create(null);
  return {
    getItem(k) { return Object.prototype.hasOwnProperty.call(m, k) ? m[k] : null; },
    setItem(k, v) { m[k] = String(v); },
    removeItem(k) { delete m[k]; },
    get data() { return m; }
  };
}

const sample = () => ({
  name: "Rohit Agarwal",
  gender: "M",
  date: "1990-08-15",
  time: "10:30:00",
  time_sure: true,
  place: { name: "Lucknow", lat: 26.8467, lon: 80.9462, tz_name: "Asia/Kolkata", country: "India", admin1: "Uttar Pradesh" }
});

check("optional marital context round trips, edits in place, and is omitted for children", () => {
  const S = api.create(mem());
  const a = S.upsert({...sample(), marital_status: "married"});
  assert.equal(S.get(a.profile.id).marital_status, "married");
  const b = S.upsert({...sample(), marital_status: "separated"});
  assert.equal(b.profile.id, a.profile.id);
  assert.equal(S.get(a.profile.id).marital_status, "separated");
  const c = S.upsert({...sample(), marital_status: "unspecified"});
  assert.equal(c.profile.id, a.profile.id);
  assert.equal(S.get(a.profile.id).marital_status, undefined);
  const child = S.upsert({...sample(), date: String(new Date().getFullYear()-5)+"-01-01", marital_status: "married"});
  assert.equal(S.get(child.profile.id).marital_status, undefined);
});

check("empty list", () => {
  const S = api.create(mem());
  assert.deepStrictEqual(S.list(), []);
});

check("upsert creates a profile with id and label", () => {
  const S = api.create(mem());
  const r = S.upsert(sample());
  assert.equal(r.ok, true);
  assert.ok(/^p_/.test(r.profile.id));
  assert.equal(r.profile.label, "Rohit Agarwal");
  assert.equal(S.list().length, 1);
  assert.equal(S.get(r.profile.id).date, "1990-08-15");
  assert.equal(S.get(r.profile.id).time_sure, true);
  assert.equal(S.get(r.profile.id).place.tz_name, "Asia/Kolkata");
});

check("same name/date/time/gender updates instead of duplicating", () => {
  const S = api.create(mem());
  const a = S.upsert(sample());
  const b = S.upsert({ ...sample(), time_sure: false, place: { ...sample().place, lat: 26.85 } });
  assert.equal(b.ok, true);
  assert.equal(b.profile.id, a.profile.id);
  assert.equal(S.list().length, 1);
  assert.equal(S.list()[0].time_sure, false);
  assert.equal(S.list()[0].place.lat, 26.85);
});

check("round trip preserves names, clock and both occurrences of a repeated time", () => {
  const store = mem();
  const record = {...sample(), called: "Ro", name_hi: "रोहित", clock: "bombay", fold: 0,
                  partner: {...sample(), name: "Partner", fold: 1}};
  const id = api.create(store).upsert(record).profile.id;
  const saved = api.create(store).get(id);
  for (const key of ["called", "name_hi", "clock", "fold"]) assert.strictEqual(saved[key], record[key]);
  assert.strictEqual(saved.partner.fold, 1);
});

check("keeps a custom label on update when label is omitted", () => {
  const S = api.create(mem());
  const a = S.upsert(sample());
  S.rename(a.profile.id, "Rohit (home)");
  const b = S.upsert(sample());
  assert.equal(b.profile.id, a.profile.id);
  assert.equal(S.get(a.profile.id).label, "Rohit (home)");
});

check("different people stay as separate profiles", () => {
  const S = api.create(mem());
  S.upsert(sample());
  S.upsert({ ...sample(), name: "Sample Devi", gender: "F", date: "1985-01-01" });
  assert.equal(S.list().length, 2);
});

check("partner is stored and a different partner is a new record", () => {
  const S = api.create(mem());
  const withP = {
    ...sample(),
    partner: { name: "Sample Devi", gender: "F", date: "1985-01-01", time: "06:00", place: { name: "New Delhi", lat: 28.6139, lon: 77.209 } }
  };
  const a = S.upsert(withP);
  assert.equal(S.list().length, 1);
  assert.equal(a.profile.partner.name, "Sample Devi");
  assert.equal(a.profile.partner.place.lat, 28.6139);
  S.upsert(sample());
  assert.equal(S.list().length, 2);
});

check("rename, remove, clearAll", () => {
  const S = api.create(mem());
  const a = S.upsert(sample());
  const b = S.upsert({ ...sample(), name: "Other", date: "1991-01-01" });
  assert.equal(S.rename(a.profile.id, "").ok, false);
  assert.equal(S.rename("nope", "X").ok, false);
  assert.equal(S.rename(a.profile.id, "  My chart  ").ok, true);
  assert.equal(S.get(a.profile.id).label, "My chart");
  assert.equal(S.remove("nope").ok, false);
  assert.equal(S.remove(a.profile.id).ok, true);
  assert.equal(S.list().length, 1);
  assert.equal(S.list()[0].id, b.profile.id);
  assert.equal(S.clearAll(), true);
  assert.deepStrictEqual(S.list(), []);
});

check("rejects invalid records and does not write them", () => {
  const S = api.create(mem());
  assert.equal(S.upsert({}).ok, false);
  assert.equal(S.upsert({ ...sample(), name: "" }).ok, false);
  assert.equal(S.upsert({ ...sample(), date: "15-08-1990" }).ok, false);
  assert.equal(S.upsert({ ...sample(), time: "10.30" }).ok, false);
  assert.equal(S.upsert({ ...sample(), gender: "X" }).ok, false);
  assert.equal(S.upsert({ ...sample(), place: { name: "X", lat: 200, lon: 0 } }).ok, false);
  assert.equal(S.upsert({ ...sample(), place: { name: "X", lat: "n", lon: "e" } }).ok, false);
  assert.deepStrictEqual(S.list(), []);
});

check("corrupt JSON and bad rows are ignored", () => {
  const st = mem();
  st.setItem(api.KEY, "not-json");
  assert.deepStrictEqual(api.create(st).list(), []);
  st.setItem(api.KEY, JSON.stringify({ v: 1, profiles: [
    { name: "Bad" },
    { ...sample(), id: "p_ok_1" },
    { ...sample(), name: "Also", date: "1992-02-02", id: "not-a-valid-id" }
  ] }));
  const list = api.create(st).list();
  assert.equal(list.length, 2);
  assert.equal(list.find(p => p.name === "Rohit Agarwal").id, "p_ok_1");
  assert.ok(/^p_/.test(list.find(p => p.name === "Also").id));
});

check("storage failure returns a storage error and does not throw", () => {
  const st = {
    getItem() { return null; },
    setItem() { const e = new Error("full"); e.name = "QuotaExceededError"; throw e; },
    removeItem() { throw new Error("nope"); }
  };
  const S = api.create(st);
  const r = S.upsert(sample());
  assert.equal(r.ok, false);
  assert.equal(r.error, "storage");
  assert.equal(S.clearAll(), false);
});

check("caps at MAX and evicts the oldest", () => {
  const S = api.create(mem());
  const ids = [];
  for (let i = 0; i < api.MAX + 3; i++) {
    const day = String(i + 1).padStart(2, "0");
    const r = S.upsert({ ...sample(), name: "P" + i, date: "1990-01-" + day });
    assert.equal(r.ok, true);
    ids.push(r.profile.id);
  }
  const left = S.list();
  assert.equal(left.length, api.MAX);
  assert.ok(!left.some(p => p.id === ids[0]));
  assert.ok(left.some(p => p.id === ids[ids.length - 1]));
});

check("profile writes do not touch theme or unlock keys, and store no tokens", () => {
  const st = mem();
  st.setItem("kv3-theme", "dark");
  st.setItem(api.UNLOCK_KEY, JSON.stringify([{ t: "tok-keep", exp: 9e12, label: "Kept" }]));
  const S = api.create(st);
  S.upsert(sample());
  S.rename(S.list()[0].id, "Renamed");
  const raw = JSON.parse(st.getItem(api.KEY));
  assert.equal(st.getItem("kv3-theme"), "dark");
  assert.ok(st.getItem(api.UNLOCK_KEY).includes("tok-keep"));
  const blob = JSON.stringify(raw);
  assert.ok(!blob.includes("tok-keep"));
  assert.equal("t" in raw.profiles[0], false);
  S.clearAll();
  assert.equal(st.getItem(api.KEY), null);
  assert.equal(st.getItem("kv3-theme"), "dark");
  assert.ok(st.getItem(api.UNLOCK_KEY).includes("tok-keep"));
});

check("listUnlocks keeps unexpired labelled tokens and drops expired or bad ones", () => {
  const st = mem();
  const now = 1_000_000;
  st.setItem(api.UNLOCK_KEY, JSON.stringify([
    { t: "live", exp: now + 3600, label: "Rohit Agarwal" },
    { t: "soon", exp: now + 30 },
    { t: "old", exp: now - 10, label: "Gone" },
    { exp: now + 9999 },
    null,
    "x"
  ]));
  const S = api.create(st);
  const u = S.listUnlocks(now);
  assert.equal(u.length, 1);
  assert.equal(u[0].t, "live");
  assert.equal(u[0].label, "Rohit Agarwal");
  assert.deepStrictEqual(S.listUnlocks(now + 4000), []);
});

check("exports the expected storage key names", () => {
  assert.equal(api.KEY, "kv3_saved_profiles");
  assert.equal(api.UNLOCK_KEY, "kv3_unlocks");
  assert.equal(api.MAX, 20);
});

if (fails) {
  console.log("\n" + fails + " failed");
  process.exit(1);
}
console.log("\nAll node saved-profile tests passed");
