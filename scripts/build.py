"""Build the list of star names adopted by the International Astronomical Union (IAU).

Sources, all from the IAU Working Group on Star Names:
  1. IAU Catalog of Star Names, the live table (names, designations, language, date, position, brightness)
  2. Naked Eye Catalog and WGSN Faints, the group's own star tables, used to check and repair positions
  3. archive/IAU-CSN.txt, the group's 2022 text edition (frozen), used for the same checks

The live table has some slips (hours turned into degrees wrongly, a star's row filled with another star's
values). Each value changed here is listed in data/corrections.csv with what the source printed.

Standard library only. Run: python3 scripts/build.py   (add --offline to read the pages kept in archive/)
"""
import csv
import datetime
import html
import math
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://exopla.net/star-names/"
PAGES = {"modern-iau-star-names": BASE + "modern-iau-star-names/",
         "naked-eye-catalog": BASE + "database/naked-eye-catalog/",
         "wgsn-faints": BASE + "database/wgsn-faints/"}
LIST_HEAD = ["proper names", "NEC+", "Designation", "HIP", "Bayer ID", "Simbad spelling", "Constellation", "Origin",
             "Language", "Reference", "Date of Adoption", "image", "image_source", "RA", "DEC", "mag", "band"]

CONSTELLATIONS = dict(p.split(":") for p in (
    "And:Andromeda|Ant:Antlia|Aps:Apus|Aqr:Aquarius|Aql:Aquila|Ara:Ara|Ari:Aries|Aur:Auriga|Boo:Bootes|Cae:Caelum|"
    "Cam:Camelopardalis|Cnc:Cancer|CVn:Canes Venatici|CMa:Canis Major|CMi:Canis Minor|Cap:Capricornus|Car:Carina|"
    "Cas:Cassiopeia|Cen:Centaurus|Cep:Cepheus|Cet:Cetus|Cha:Chamaeleon|Cir:Circinus|Col:Columba|Com:Coma Berenices|"
    "CrA:Corona Australis|CrB:Corona Borealis|Crv:Corvus|Crt:Crater|Cru:Crux|Cyg:Cygnus|Del:Delphinus|Dor:Dorado|"
    "Dra:Draco|Equ:Equuleus|Eri:Eridanus|For:Fornax|Gem:Gemini|Gru:Grus|Her:Hercules|Hor:Horologium|Hya:Hydra|"
    "Hyi:Hydrus|Ind:Indus|Lac:Lacerta|Leo:Leo|LMi:Leo Minor|Lep:Lepus|Lib:Libra|Lup:Lupus|Lyn:Lynx|Lyr:Lyra|"
    "Men:Mensa|Mic:Microscopium|Mon:Monoceros|Mus:Musca|Nor:Norma|Oct:Octans|Oph:Ophiuchus|Ori:Orion|Pav:Pavo|"
    "Peg:Pegasus|Per:Perseus|Phe:Phoenix|Pic:Pictor|Psc:Pisces|PsA:Piscis Austrinus|Pup:Puppis|Pyx:Pyxis|"
    "Ret:Reticulum|Sge:Sagitta|Sgr:Sagittarius|Sco:Scorpius|Scl:Sculptor|Sct:Scutum|Ser:Serpens|Sex:Sextans|"
    "Tau:Taurus|Tel:Telescopium|Tri:Triangulum|TrA:Triangulum Australe|Tuc:Tucana|UMa:Ursa Major|UMi:Ursa Minor|"
    "Vel:Vela|Vir:Virgo|Vol:Volans|Vul:Vulpecula").split("|"))
CODE = {v.replace(" ", ""): k for k, v in CONSTELLATIONS.items()}

# The source's language column holds spelling variants, regions and notes. Anything not listed passes through as it is.
NOT_STATED = "Not stated"
COINED = "Modern coinage"
LANGUAGES = {
    "": NOT_STATED, "NEWC": NOT_STATED, "unknown": NOT_STATED, "corrupted": NOT_STATED,
    "fictional": COINED, "Contemporary": COINED,
    "Ancient Greek": "Greek", "Latin?": "Latin", "Chinese (Simplified)": "Chinese", "Tunisian Arabic": "Arabic",
    "Arabic, Latin": "Arabic; Latin", "Greco-Roman": "Greek; Latin", "Graeco-Latin": "Greek; Latin",
    "Greco-Hebrew": "Greek; Hebrew", "Sumerian and Greek": "Sumerian; Greek", "Sanskrit, Javanese": "Sanskrit; Javanese",
    "Malay-Dutch": "Malay; Dutch", "Makassar & Bugi": "Makassarese; Buginese", "Norse": "Old Norse", "Taino": "Taíno",
    "Aboriginal/ Wardaman": "Wardaman", "Aboriginal/ Kamilaroi/ Euahlayi": "Kamilaroi; Euahlayi",
    "Aboriginal/ Boorong": "Boorong", "African/ Mursi": "Mursi", "Polynesian/Tuamotu": "Tuamotuan",
    "San / Khoekhoe": "San; Khoekhoe", "\\Xam-dialect of Khoe": "ǀXam", "Hawaii'ian": "Hawaiian", "Lavtian": "Latvian",
    "Lenguistica U’wa language, also known as Tunebo.": "U'wa", "Nawat language": "Nawat", "Nias language": "Nias",
    "Kʼicheʼ language": "K'iche'", "Cree language": "Cree", "Tupi languages": "Tupi", "Slavic languages": "Slavic",
    "Bahasa Melyu": "Malay", "Bahasa Indonesia": "Indonesian", "Aztec": "Nahuatl", "Zambian": "Zambian languages",
    "Sesotho, Se Tswana and SePedi": "Sotho; Tswana; Pedi", "Ethiopian": "Ethiopian languages",
}
CONTEST = "NameExoWorlds public contest"
GROUP = "Working Group on Star Names"

# HIP 65426: both the live table (blank) and WGSN Faints (195.41) lack a sound value.
# Position from the Hipparcos Catalogue (ESA 1997).
MANUAL = {"Matza": (201.150407, -51.504458, "right ascension from the Hipparcos Catalogue; blank in the list")}

# Adoption dates the live table prints wrongly. The right ones are in the group's bulletins 1 and 2 and its 2022 text edition.
DATES = {"Copernicus": ("2016-07-20", "2015-12-15"), "Tonatiuh": ("2016-07-20", "2015-12-15"),
         "Markab": ("2017-06-30", "2016-06-30"), "Yed Prior": ("2016-11-06", "2016-10-05"),
         "Aljanah": ("2016-06-30", "2017-06-30"), "Jishui": ("2019-12-17", "2017-06-30")}
DATE_WHY = "date differs from the group's bulletin and its 2022 edition, which are used here"


def page(name):
    keep = ROOT / "archive" / f"{name}.html"
    if "--offline" in sys.argv:
        return keep.read_text(encoding="utf-8")
    req = urllib.request.Request(PAGES[name], headers={"User-Agent": "DataHub (+https://datahub.io)"})
    for attempt in range(5):
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                body = r.read().decode("utf-8")
            keep.write_text(body, encoding="utf-8")
            return body
        except urllib.error.HTTPError as e:
            if e.code < 500:
                raise
        except (urllib.error.URLError, TimeoutError, ConnectionError):
            pass
        time.sleep(10 * (attempt + 1))
    raise SystemExit(f"could not fetch {PAGES[name]}")


def table(text, first):
    """Rows of the page's data table as dicts, header repeats and footer dropped."""
    for t in re.findall(r"(?s)<table.*?</table>", text):
        rows = [[re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", c))).strip()
                 for c in re.findall(r"(?s)<t[dh][^>]*>(.*?)</t[dh]>", r)] for r in re.findall(r"(?s)<tr.*?</tr>", t)]
        if rows and rows[0][0] == first:
            return rows[0], [dict(zip(rows[0], r)) for r in rows[1:] if r[0] != first]
    raise SystemExit(f"no table starting with {first!r}")


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def apart(a, b):
    """Approximate separation of two (ra, dec) positions in degrees."""
    dra = (a[0] - b[0] + 180) % 360 - 180
    return math.hypot(dra * math.cos(math.radians(a[1])), a[1] - b[1])


def slipped(pos):
    """The position after the source's usual slip: the minutes of right ascension not multiplied by 15."""
    hours = math.floor(pos[0] / 15)
    return 15 * hours + (pos[0] - 15 * hours) / 15, pos[1]


def plain(s):
    """Accents dropped, as in the 2022 text edition."""
    return "".join(c for c in unicodedata.normalize("NFKD", s) if not unicodedata.combining(c))


def text_edition():
    out = {}
    for line in (ROOT / "archive" / "IAU-CSN.txt").read_text(encoding="utf-8").splitlines():
        m = re.search(r"\s(\S+)\s+(\S+)\s+\S+\s+\S+\s+(\d+\.\d+)\s+(-?\d+\.\d+)\s+(\d{4}-\d\d-\d\d)", line)
        if m and line[0] not in "#$":
            out[line[:18].strip()] = {"mag": m[1], "band": m[2], "pos": (float(m[3]), float(m[4])), "date": m[5]}
    assert len(out) == 451, len(out)
    return out


def main():
    head, names = table(page("modern-iau-star-names"), "proper names")
    assert head == LIST_HEAD, head
    head, nec = table(page("naked-eye-catalog"), "NEC")
    assert {"NEC", "Name", "HIP", "RA2000", "DE2000", "Vmag", "HR", "constellation"} <= set(head) and len(nec) > 9000
    head, faints = table(page("wgsn-faints"), "WGSN-ID")
    assert {"WGSN-ID", "RA2000", "DE2000", "Vmag", "constellation"} <= set(head) and len(faints) > 140
    old = text_edition()
    nec_id = {r["NEC"].replace(",", ""): r for r in nec}
    nec_hip = {}
    for r in nec:
        hip = re.sub(r"\D", "", r["HIP"])
        if hip:
            nec_hip.setdefault(hip, []).append(r)
    faint_id = {r["WGSN-ID"]: r for r in faints}

    rows, fixes = [], []
    today = datetime.date.today().isoformat()
    for x in names:
        name, ascii_name, wid = x["proper names"], plain(x["Simbad spelling"]), x["NEC+"].replace(",", "")
        fix = lambda field, was, now, why: fixes.append(
            {"name": name, "field": field, "published_value": was, "value_used": now, "reason": why})

        # The same star in the group's own star tables: by Hipparcos number first, then by the group's own number
        ref = nec_id.get(wid)
        if x["HIP"] in nec_hip and not (ref and re.sub(r"\D", "", ref["HIP"]) in ("", x["HIP"])):
            ref = min(nec_hip[x["HIP"]], key=lambda r: (name not in r["Name"], num(r["Vmag"]) or 99))
        faint = faint_id.get(wid, {})

        designation = re.sub(r"^HR 0+", "HR ", x["Designation"].strip("- "))
        by_hr = [re.sub(r"\D", "", r["HIP"]) for r in nec if "HR " + r["HR"] == designation]
        if ref and ref["HR"] and x["HIP"] in nec_hip and by_hr and "" not in by_hr and x["HIP"] not in by_hr:
            fix("designation", designation, "HR " + ref["HR"], "number belonged to another star; the Hipparcos number and Greek-letter name agree on this one")
            designation = "HR " + ref["HR"]

        ra, dec = num(x["RA"]), num(x["DEC"])
        pos = (ra, dec) if ra is not None and dec is not None else None
        good, why = pos, ""
        checks = []
        if ref:
            checks.append((float(ref["RA2000"]), float(ref["DE2000"])))
        if ascii_name in old:
            checks.append(old[ascii_name]["pos"])
        if faint.get("RA2000") and num(faint["RA2000"]):
            checks.append((float(faint["RA2000"]), float(faint["DE2000"])))
        if name in MANUAL and not pos:
            good, why = MANUAL[name][:2], MANUAL[name][2]
        elif not pos:
            good, why = (checks[0], "blank in the list; taken from the group's other tables") if checks else (None, "")
        else:
            slips = [c for c in checks if apart(pos, slipped(c)) <= 0.02 and apart(pos, c) > 0.1]
            # Ignore a table that has the slip itself, and the faint table where it is the only witness
            sound = [c for c in checks if not (apart(c, slipped(pos)) <= 0.02 and apart(pos, c) > 0.02)]
            if slips:
                good, why = slips[0], "right ascension converted wrongly from hours to degrees"
            elif sound and (ref or ascii_name in old) and min(apart(pos, c) for c in sound) > 0.05:
                good, why = sound[0], "position belonged to another star or was mistyped"
        if good != pos:
            fix("position", f"{x['RA']} {x['DEC']}".strip(), f"{good[0]:.6g} {good[1]:.6g}" if name in MANUAL else f"{good[0]} {good[1]}", why)

        mag, band = num(x["mag"]), x["band"]
        ref_mag = num(ref["Vmag"]) if ref else num(faint.get("Vmag"))
        # Where the 2022 edition agrees with the list, the list is right: Acrux is 1.33, its pair together 0.76
        backed = mag is not None and ascii_name in old and num(old[ascii_name]["mag"]) is not None and abs(num(old[ascii_name]["mag"]) - mag) < 0.02
        if mag is not None and not backed and ref and ref_mag is not None and abs(mag - ref_mag) > 0.5:
            fix("magnitude", x["mag"], ref["Vmag"], "brightness belonged to another star or was mistyped")
            mag = ref_mag
        elif mag is None and ref_mag:   # the faint table prints 0.00 where it has no value
            fix("magnitude", x["mag"], f"{ref_mag:g}", "blank in the list; taken from the group's other tables")
            mag, band = ref_mag, "V"
        if mag is not None and not band:
            if int(wid) < 10000:
                band = "V"
            elif ascii_name in old and num(old[ascii_name]["mag"]) is not None and abs(num(old[ascii_name]["mag"]) - mag) < 0.02:
                band = old[ascii_name]["band"]

        code = x["Constellation"]
        assert code in CONSTELLATIONS, (name, code)
        ref_code = CODE.get((ref or faint).get("constellation", ""), code)
        if ref_code != code:
            fix("constellation", code, ref_code, "the star lies in the neighbouring constellation")
            code = ref_code

        date = x["Date of Adoption"].replace("/", "-")
        assert re.fullmatch(r"\d{4}-\d\d-\d\d", date) and "2015-12-15" <= date <= today, (name, date)
        # Names chosen by the public: 2015, 2019 and 2022 contests. Every name dated 2019-12-17 is from the second
        # contest except Jishui, which already stood in the 2017 list.
        ref_text = x["Reference"]
        contest = "NameExoWorlds" in ref_text or "NEWC" in ref_text or (date == "2019-12-17" and name != "Jishui")
        assert not (contest and name == "Jishui")
        # Repaired only while the list still prints the wrong date
        if name in DATES and date == DATES[name][0]:
            fix("date_adopted", date, DATES[name][1], DATE_WHY)
            date = DATES[name][1]
        rows.append({
            "name": name, "name_ascii": ascii_name, "constellation": CONSTELLATIONS[code], "constellation_code": code,
            "designation": designation, "hipparcos_number": x["HIP"], "bayer_flamsteed": x["Bayer ID"],
            "right_ascension_deg": f"{good[0]:.6f}".rstrip("0").rstrip(".") if good else "",
            "declination_deg": f"{good[1]:.6f}".rstrip("0").rstrip(".") if good else "",
            "magnitude": f"{mag:.2f}" if mag is not None else "", "magnitude_band": band if mag is not None else "",
            "language": LANGUAGES.get(x["Language"], x["Language"]), "language_as_published": x["Language"],
            "chosen_by": CONTEST if contest else GROUP, "date_adopted": date})

    rows.sort(key=lambda r: (r["date_adopted"], r["name_ascii"]))
    fixes.sort(key=lambda r: (r["name"], r["field"]))
    assert len(rows) >= 690 and len({r["name"] for r in rows}) == len(rows) == len({r["name_ascii"] for r in rows})
    for r in rows:
        assert r["right_ascension_deg"] and 0 <= float(r["right_ascension_deg"]) < 360 and -90 <= float(r["declination_deg"]) <= 90, r
        assert not r["magnitude"] or -2 < float(r["magnitude"]) < 26, r
    assert len({f["name"] for f in fixes if f["field"] == "position"}) < 60, "too many repairs: has the source changed?"
    missing = set(old) - {r["name_ascii"] for r in rows}
    assert not missing, f"names in the 2022 edition no longer listed: {missing}"

    # Mazaalai is the one name where the list (24 February 2020) and the 2022 edition (1 March 2020) still differ
    differ = {r["name"] for r in rows if r["name_ascii"] in old and old[r["name_ascii"]]["date"] != r["date_adopted"]}
    print("dates that differ from the 2022 edition:", sorted(differ))
    assert differ <= {"Mazaalai"}, differ

    # Counts per year, every year present, and per language
    years = range(2015, int(rows[-1]["date_adopted"][:4]) + 1)
    by_year = Counter((int(r["date_adopted"][:4]), r["chosen_by"]) for r in rows)
    year_rows = [{"year": y, "chosen_by": g, "names": by_year[y, g]} for y in years for g in (GROUP, CONTEST)]
    before, since = Counter(), Counter()
    for r in rows:
        for lang in r["language"].split("; "):
            (before if r["date_adopted"] < "2024" else since)[lang] += 1
    lang_rows = [{"language": l, "names": before[l] + since[l], "adopted_2015_to_2023": before[l], "adopted_since_2024": since[l]}
                 for l in sorted(set(before) | set(since), key=lambda l: (-before[l] - since[l], l))]
    assert sum(r["names"] for r in year_rows) == len(rows)

    for fn, data in (("names", rows), ("names-by-year", year_rows), ("names-by-language", lang_rows), ("corrections", fixes)):
        with open(ROOT / "data" / f"{fn}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(data[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(data)
    print(f"{len(rows)} names to {rows[-1]['date_adopted']}, {len(lang_rows)} languages, {len(fixes)} values repaired")


if __name__ == "__main__":
    main()
