"""Download Stockholm's monthly temperatures from the Swedish weather service, SMHI.
    python3 scripts/fetch.py        (standard library only)

Writes archive/smhi_98230_*.csv (the automatic station at the old observatory) and archive/sources.json.
The long record to 2020 is Anders Moberg's, version 3, published once in 2021. Its three files are kept in
archive/ as downloaded and are only fetched again if one is missing.
"""
import datetime, hashlib, io, json, pathlib, time, urllib.request, zipfile

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
BOLIN = "https://bolin.su.se/data/uploads/stockholm-historical-temps-monthly-3.zip"
SMHI = "https://opendata-download-metobs.smhi.se/api/version/1.0/parameter/22/station/98230/period/{}/data.csv"


def get(url):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                return r.read()
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {url}: {e}")
            time.sleep(10 * attempt)


ARCHIVE.mkdir(exist_ok=True)
kinds = ("nonhom", "homo", "adjust")
if not all((ARCHIVE / f"bolin_v3_{k}.csv").exists() for k in kinds):
    z = zipfile.ZipFile(io.BytesIO(get(BOLIN)))
    for k in kinds:
        name = next(n for n in z.namelist() if n.endswith(f"_{k}.csv"))
        (ARCHIVE / f"bolin_v3_{k}.csv").write_bytes(z.read(name))
urls = {f"bolin_v3_{k}.csv": BOLIN for k in kinds}
for period in ("corrected-archive", "latest-months"):
    body = get(SMHI.format(period))
    if b"98230" not in body[:600]:
        raise SystemExit(f"fetch: the {period} file is not for station 98230")
    (ARCHIVE / f"smhi_98230_{period}.csv").write_bytes(body)
    urls[f"smhi_98230_{period}.csv"] = SMHI.format(period)
files = [{"name": n, "url": u, "bytes": (ARCHIVE / n).stat().st_size,
          "sha256": hashlib.sha256((ARCHIVE / n).read_bytes()).hexdigest()} for n, u in urls.items()]
(ARCHIVE / "sources.json").write_text(json.dumps(
    {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}, indent=2) + "\n")
print("fetched", ", ".join(urls))
