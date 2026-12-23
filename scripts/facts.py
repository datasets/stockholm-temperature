"""Print the figures quoted in README.md, datapackage.json and FACT.md:  python3 scripts/facts.py"""
import csv, pathlib
D = pathlib.Path(__file__).resolve().parent.parent / "data"
Y = {int(r["year"]): r for r in csv.DictReader(open(D / "yearly.csv"))}
T = {y: float(r["temperature_adjusted"]) for y, r in Y.items()}
M = {y: float(r["temperature_measured"]) for y, r in Y.items()}
m = list(csv.DictReader(open(D / "monthly.csv")))
av = lambda d, a, b: sum(d[y] for y in range(a, b + 1)) / (b - a + 1)
last = max(T)
for a, b in ((1756, 1855), (1850, 1900), (1961, 1990), (last - 29, last)):
    print(f"{a}-{b}: adjusted {av(T, a, b):.2f}, measured {av(M, a, b):.2f}")
print("warmest", [(y, T[y]) for y in sorted(T, key=T.get, reverse=True)[:10]])
print("coldest", [(y, T[y]) for y in sorted(T, key=T.get)[:5]])
print("8.0 or more", [y for y in T if T[y] >= 8.0])
base = av(T, 1756, 1855)
print(f"below the 1756-1855 average ({base:.2f}) since 1988:", [y for y in T if y >= 1988 and T[y] < base])
k = sorted(m, key=lambda r: float(r["temperature_adjusted"]))
print("coldest month", k[0], "| warmest", k[-1], k[-2])
A = {y: float(r["average_30_years"]) for y, r in Y.items() if r["average_30_years"]}
print("highest 30-year average before 1990", max((v, y) for y, v in A.items() if y < 1990), "| latest", A[last])
print(open(D / "seasons.csv").read())
