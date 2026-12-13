# quick counter for ads.txt / app-ads.txt files I saved from the sites
# run: python adstxt_count.py ndtv_ads.txt

import sys

path = sys.argv[1]
direct = 0
reseller = 0
dupes = 0
broken = []
seen = set()
google_ids = []

for line in open(path, encoding="utf-8", errors="replace"):
    line = line.split("#")[0].strip()
    if not line or "=" in line:
        continue

    parts = [p.strip() for p in line.split(",")]
    if len(parts) < 3 or "." not in parts[0] or parts[2].upper() not in ("DIRECT", "RESELLER"):
        broken.append(line)
        continue

    key = (parts[0].lower(), parts[1].lower(), parts[2].upper())
    if key in seen:
        dupes += 1
    seen.add(key)

    if parts[2].upper() == "DIRECT":
        direct += 1
        if parts[0].lower() == "google.com":
            google_ids.append(parts[1])
    else:
        reseller += 1

print(path)
print(f"  seller lines: {direct + reseller} (DIRECT {direct}, RESELLER {reseller})")
print(f"  duplicates: {dupes}")
print(f"  broken lines: {len(broken)}")
for b in broken:
    print("    " + b)
print(f"  google DIRECT ids: {len(google_ids)}")
for g in google_ids:
    print("    " + g)
