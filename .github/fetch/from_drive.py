"""One-off: copy the seven large sefarim from Jaime's Drive (view links he turned on, 2026-12-24) into
assets/books/, checking each file's exact size against his Drive copy."""
import os, urllib.request
BOOKS = {  # slug: (Drive file id, exact bytes)
    "kli-yakar": ("1JBFNt8lkWCBk9DSDX5xPzcVyngahGevF", 131558135),
    "kli-chemda": ("1pzMfb_U3-FyGQohRbyv7nfZM-EA4LfhN", 90275514),
    "kli-paz": ("1OU0_Cp2EHhywMSFJtVLZC0lGTh2Y9vnI", 61399998),
    "hamaalot-lishlomo": ("1wJgJv4w8uVfga8n8_aDD-oSNIQlqDLzH", 40344358),
    "teruat-melech": ("1Fd9plpnwIumUYT6YJqOxorAtIrucSNXH", 12829686),
    "magen-avraham": ("1Yw2JANggVK9UMgAxP05J0Nsgikyx4kvp", 11546165),
    "degel-machaneh-efraim": ("1QDmIQt6T6VDKm-zrEXSLjXyhyIUIWwKI", 11245618),
}
os.makedirs("assets/books", exist_ok=True)
ok, bad = [], []
for slug, (fid, want) in BOOKS.items():
    url = f"https://drive.usercontent.google.com/download?id={fid}&export=download&confirm=t"
    path = f"assets/books/{slug}.pdf"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=600) as r, open(path, "wb") as fh:
            while True:
                b = r.read(1 << 20)
                if not b: break
                fh.write(b)
    except Exception as e:
        print(f"{slug}: {e}"); bad.append(slug); continue
    got = os.path.getsize(path); head = open(path, "rb").read(5)
    if got != want or head != b"%PDF-":
        print(f"{slug}: got {got} bytes starting {head!r}, wanted {want} (is the link on?)"); os.remove(path); bad.append(slug)
    else:
        print(f"{slug}: ok, {got} bytes"); ok.append(slug)
print("OK", ok); print("NOT COPIED", bad)
