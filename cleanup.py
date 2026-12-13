# cleanup.py - flags problems in the inventory export and writes cleaned_inventory.csv
# run: python cleanup.py

import csv

INPUT_FILE = "inventory_raw.csv"
OUTPUT_FILE = "cleaned_inventory.csv"

publisher_names = {
    "JioHotstar": "JioHotstar",
    "facebook.com": "Meta (Facebook)",
    "whatsapp.com": "Meta (WhatsApp)",
    "Netflix": "Netflix",
    "bhaskar.com": "Dainik Bhaskar",
    "Dainik Bhaskar": "Dainik Bhaskar",
    "Zee News": "Zee News",
    "ndtv.com": "NDTV",
    "ndtv.in": "NDTV",
    "NDTV": "NDTV",
    "Way2News": "Way2News",
    "Way2News - Short News App": "Way2News",
    "dailyhunt.in": "Dailyhunt",
    "Roblox": "Roblox",
    "sarkariresult.com": "Sarkari Result",
}

meta_sites = ["facebook.com", "whatsapp.com"]
check_if_live = ["Netflix"]

language_fixes = {
    "bhaskar.com": "Hindi",
    "Zee News": "Hindi",
    "ndtv.in": "Hindi",
}

brand_safety = {
    "Roblox": "young / child audience, strict ad rules",
    "sarkariresult.com": "ad-heavy results site, check quality",
}

reach_check = {"2": "130.4M CTV reach looks too high for connected TV in India"}

placeholder_cpm = "60"  # 9 rows have exactly this, looks like a default


def get_environment(platform, environment):
    if platform == "CTV" or environment == "CTV":
        return "CTV"
    if "App" in environment or platform == "App":
        return "App"
    return "Web"


def set_action(current, new):
    # remove > verify > fix > keep, don't downgrade
    order = ["keep", "fix", "verify", "remove"]
    if order.index(new) > order.index(current):
        return new
    return current


with open(INPUT_FILE, newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))

count = {}
for r in rows:
    pub = publisher_names.get(r["site_or_app"], r["site_or_app"])
    count[pub] = count.get(pub, 0) + 1

output = []
for r in rows:
    name = r["site_or_app"]
    pub = publisher_names.get(name, name)
    language = r["language"]
    flags = []
    notes = []
    action = "keep"

    if name in meta_sites:
        flags.append("not_buyable_in_dv360")
        notes.append("Meta inventory (incl. WhatsApp Status ads) is sold only through Meta Ads Manager, not DV360")
        action = "remove"

    if name in check_if_live:
        flags.append("check_inventory_exists")
        notes.append("confirm Netflix ad tier is live in India before planning")
        action = set_action(action, "verify")

    if count[pub] > 1:
        flags.append("same_publisher_multiple_rows")
        notes.append(f"{pub} appears {count[pub]} times; reach can't simply be added up")

    if name in language_fixes:
        flags.append("language_looks_wrong")
        notes.append(f"labelled {language}, likely {language_fixes[name]}")
        language = language_fixes[name] + " (to verify)"
        action = set_action(action, "fix")

    if "+" in language or language == "Multilingual":
        flags.append("language_unclear")
        notes.append("language field is incomplete or too vague to target")
        action = set_action(action, "fix")

    if r["floor_cpm_inr"] == placeholder_cpm:
        flags.append("cpm_looks_like_placeholder")
        notes.append("floor CPM is the default 60; needs real pricing")
        if action == "keep":
            action = "verify"

    if name in brand_safety:
        flags.append("brand_safety_check")
        notes.append(brand_safety[name])
        if action == "keep":
            action = "verify"

    if r["row"] in reach_check:
        flags.append("reach_looks_inflated")
        notes.append(reach_check[r["row"]])
        if action == "keep":
            action = "verify"

    if name == "Way2News - Short News App":
        flags.append("category_mismatch")
        notes.append("short news app labelled Mobile OTT / Video; this is the iOS name of the same Way2News app as row 12")

    output.append({
        "row": r["row"],
        "site_or_app": name,
        "canonical_publisher": pub,
        "environment_clean": get_environment(r["platform"], r["environment"]),
        "media_type": r["media_type"],
        "reach_m": r["reach_m"],
        "reach_note": "source, time period and dedupe unknown",
        "floor_cpm_inr": r["floor_cpm_inr"],
        "language_original": r["language"],
        "language_clean": language,
        "issue_flags": "; ".join(flags) if flags else "none found",
        "action": action,
        "notes": "; ".join(notes),
    })

with open(OUTPUT_FILE, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=output[0].keys())
    writer.writeheader()
    writer.writerows(output)

print(f"Wrote {len(output)} rows to {OUTPUT_FILE}")
for a in ["remove", "verify", "fix", "keep"]:
    print(f"  {a}: {sum(1 for o in output if o['action'] == a)}")
print("Publishers with more than one row:", ", ".join(p for p in count if count[p] > 1))
