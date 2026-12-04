"""Guard against book names, translators and chapter/verse citations in shipped code, data and report text.

The names themselves are not kept in this repository: only salted SHA-256 prefixes of the lower-cased phrases
(1 to 3 words) are stored, so this file can sit in the public source bundle without carrying them.
The full sourced rule base stays in the private research library, not here."""
import hashlib, re

_SALT = "kv3ref|"
REF_HASHES = frozenset({
    "06c7dae236620a9166c6",
    "090ac2512b44a34317ee",
    "1681b155086fa75b3ea2",
    "16f467cb9d3629980690",
    "17893321d149c763cedc",
    "26e93ef767926a1fada4",
    "2be12bdf364ab6279c81",
    "2c7cce1903d6a0a4fa0d",
    "354b34368f2ae6af9cfd",
    "3a8c25fa37f8ec4cfbd1",
    "3f4fe793f07204aa8dc6",
    "429f699971cbcaa087e5",
    "45b3c88be175450d3d31",
    "50b36a283aec1961d11c",
    "51dc8f6c25cf1920cec8",
    "52a43cafab5c2dd1bb3c",
    "52c523403f46d51cc17e",
    "591aa8853810652d326c",
    "5befefaf003a005c2760",
    "5cbc8bd165e03b777fee",
    "5ebdaf7d74df43b1fc72",
    "5f1b3f112fb16a286a81",
    "60d29436e34be9d1ec93",
    "65269b9bb7f8ee92974d",
    "72c03c0400742fea68b4",
    "731e2e2ceb65362e9548",
    "7473fcd864ded8436dce",
    "77ffb2f358b906b70aa8",
    "7ef5d235f6fbba03770a",
    "895f9b29d1a020a5b6c3",
    "8f805c7d772a6398ec28",
    "994fcc391b15adca9c60",
    "99b645fc1315c07147f3",
    "99f633ed26a541fc574f",
    "a2898573789fb711eb67",
    "a612cc6828399370edec",
    "a70ca029472e74e8dff6",
    "acb0f276ca553fee67bc",
    "b8edfc98300c795cac2b",
    "baa7396786dfa080e0f4",
    "c4a5d1ac9b53e2b2a69d",
    "cc04b672878bd9a394e8",
    "ce0372ccc21f75651a95",
    "d30455975b284f3b060a",
    "d7df274d50324f562766",
    "d8dc8796cd6898e5bbf9",
    "deb21df66416ff2e19e1",
    "e5ea8dd7d52dafd9b9d6",
    "f1c8e50d175d97e42825",
    "f630235127929cd47041",
    "f6a882c90133b370a41e",
    "fe73b13ff9faa088fbb6",
})
CITE = re.compile(r"(?i)(?:\b(?:ch(?:apter)?|adhy[aā]ya|[sś]l[oō]ka|shloka|verses?)\.?\s*\d+|\bvv?\.\s*\d+|(?:श्लोक|अध्याय)\s*[\d०-९]+)")
_TOK = re.compile(r"[0-9a-zāśṣṇ'\u0900-\u097F]+(?:-[0-9a-z]+)*")

def _h(s): return hashlib.sha256((_SALT + s).encode()).hexdigest()[:20]

def find_refs(text):
    """Return the reference-like phrases found in text (book/author/translator names, source codes, chapter/verse cites)."""
    low = (text or "").lower().replace("\u2019", "'")
    hits = []
    toks = [t.strip("'") for t in _TOK.findall(low)]
    toks = [t for t in toks if t]
    for seq in (toks, [p for t in toks for p in t.split("-")]):
        seq = [t[:-2] if t.endswith("'s") else t for t in seq]
        for n in (1, 2, 3):
            for i in range(len(seq) - n + 1):
                ph = " ".join(seq[i:i + n])
                if _h(ph) in REF_HASHES: hits.append(ph)
    for t in toks:
        if _h(t) in REF_HASHES: hits.append(t)
    hits += [m.group(0) for m in CITE.finditer(text or "")]
    return sorted(set(hits))
