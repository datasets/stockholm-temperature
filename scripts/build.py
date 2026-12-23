"""Build data/ from archive/: Stockholm's temperature by month and by year since 1756.
    python3 scripts/build.py        (standard library only)

To 2020: Anders Moberg's record, version 3 (measured = "nonhom", adjusted = "adjust").
From 2021: SMHI's monthly means for the same site. The adjusted figure applies the same correction for the
city's warmth that Moberg applied in 2001-2020, which is the same every year for a given calendar month.
"""
import calendar, csv, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
A, OUT = ROOT / "archive", ROOT / "data"


def stop(msg):
    raise SystemExit("build: " + msg)


def bolin(kind):
    with open(A / f"bolin_v3_{kind}.csv", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    names = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
    month = {(int(r["year"]), i + 1): float(r[n]) for r in rows for i, n in enumerate(names)}
    if len(month) != 265 * 12 or not all(-25 < v < 30 for v in month.values()):
        stop(f"unexpected {kind} file")
    return month, {int(r["year"]): float(r["ann"]) for r in rows}


def smhi():
    out = {}
    for period in ("corrected-archive", "latest-months"):  # the later file only adds the last few months
        for line in open(A / f"smhi_98230_{period}.csv", encoding="utf-8-sig"):
            p = line.split(";")
            if len(p) > 4 and len(p[2]) == 7 and p[2][4] == "-":
                out.setdefault((int(p[2][:4]), int(p[2][5:])), float(p[3]))
    return out


def year_mean(months, y):
    days = [calendar.monthrange(y, m)[1] for m in range(1, 13)]
    return sum(months[y, m] * d for m, d in zip(range(1, 13), days)) / sum(days)


def mean(v):
    return sum(v) / len(v)


measured, measured_year = bolin("nonhom")
homog, _ = bolin("homo")
adjusted, adjusted_year = bolin("adjust")
station = smhi()

# 1. the station has to match the long record where they overlap
diffs = [abs(measured[y, m] - station[y, m]) for y in range(2013, 2021) for m in range(1, 13)]
if max(diffs) > 0.15 or mean(diffs) > 0.03:
    stop(f"SMHI no longer matches Moberg for 2013-2020 (largest gap {max(diffs):.2f})")
# 2. the correction for the city: fixed for each calendar month in 2001-2020
shift = {}
for m in range(1, 13):
    d = [homog[y, m] - measured[y, m] for y in range(2001, 2021)]
    if max(d) - min(d) > 0.25:
        stop(f"the correction for month {m} is not constant")
    shift[m] = mean(d)
# 3. whole years made from months have to match Moberg's own, made from days
for y in range(1900, 2021):
    if abs(year_mean(adjusted, y) - adjusted_year[y]) > 0.11:
        stop(f"{y}: the year doesn't match its months")

last = max(station)
source = {k: "Moberg" for k in measured}
y, m = 2021, 1
while (y, m) <= last:
    if (y, m) not in station:
        stop(f"no SMHI figure for {y}-{m:02d}")
    measured[y, m] = station[y, m]
    adjusted[y, m] = round(station[y, m] + shift[m], 1)
    source[y, m] = "SMHI"
    y, m = (y + 1, 1) if m == 12 else (y, m + 1)

OUT.mkdir(exist_ok=True)
with open(OUT / "monthly.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["month", "temperature_adjusted", "temperature_measured", "source"])
    for (y, m) in sorted(measured):
        w.writerow([f"{y}-{m:02d}", f"{adjusted[y, m]:.1f}", f"{measured[y, m]:.1f}", source[y, m]])

for y in range(2021, last[0] + 1):
    if (y, 12) in measured:
        exact = {(y, m): station[y, m] + shift[m] for m in range(1, 13)}
        adjusted_year[y] = round(year_mean(exact, y), 1)
        measured_year[y] = round(year_mean(measured, y), 1)
years = sorted(adjusted_year)
seasons = {"winter": [(-1, 12), (0, 1), (0, 2)], "spring": [(0, 3), (0, 4), (0, 5)],
           "summer": [(0, 6), (0, 7), (0, 8)], "autumn": [(0, 9), (0, 10), (0, 11)]}
with open(OUT / "yearly.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["year", "temperature_adjusted", "average_30_years", "temperature_measured", *seasons, "source"])
    for y in years:
        past = [adjusted_year[k] for k in range(y - 29, y + 1) if k in adjusted_year]
        s = []
        for months in seasons.values():
            keys = [(y + dy, m) for dy, m in months]
            if all(k in adjusted for k in keys):
                n = [calendar.monthrange(*k)[1] for k in keys]
                s.append(f"{sum(adjusted[k] * d for k, d in zip(keys, n)) / sum(n):.1f}")
            else:
                s.append("")
        w.writerow([y, f"{adjusted_year[y]:.1f}", f"{mean(past):.2f}" if len(past) == 30 else "",
                    f"{measured_year[y]:.1f}", *s, source[y, 1]])
rows = {int(r["year"]): r for r in csv.DictReader(open(OUT / "yearly.csv"))}
top = max(rows)
with open(OUT / "seasons.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["season", "average_first_100_years", "average_latest_30_years", "change", "latest_period"])
    for s in seasons:
        then = mean([float(rows[y][s]) for y in range(1757, 1857)])
        now = mean([float(rows[y][s]) for y in range(top - 29, top + 1)])
        w.writerow([s.capitalize(), f"{then:.1f}", f"{now:.1f}", f"{now - then:.1f}", f"{top - 29}-{top}"])
print(f"{len(measured)} months to {last[0]}-{last[1]:02d}, {len(years)} whole years to {years[-1]}; "
      f"correction by month {[round(v, 2) for v in shift.values()]}")
