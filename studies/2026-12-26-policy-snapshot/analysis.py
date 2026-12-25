"""Independent closed-form oracle and summary from the persisted trace."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

OUT = Path("results")


def analyze():
    groups = defaultdict(Counter)
    expected = {(n, case, load, k, mode)
                for n in (1, 8, 32) for case in ("permit", "deny", "revoke")
                for k in range(2*n)
                for load in (["single", "double", "purge"] if k else ["quiet"])
                for mode in ("pin", "retry", "live")}
    with (OUT / "raw.csv").open() as f:
        for row in csv.DictReader(f):
            n, k, opens, pins, mixed, permits, last = (
                int(row[key]) for key in "n cut opens pins mixed permits latest".split())
            mode, load, case = (row[key] for key in ("mode", "load", "case"))
            expected.remove((n, case, load, k, mode))
            held = mode == "pin"
            retry = mode == "retry" and k > 0
            missing = held and load == "purge"
            exhausted = retry and load == "double"
            status = "missing" if missing else "exhausted" if exhausted else "ok"
            first = "0"*k + "1"*(2*n-k) if k and not held else "0"*(2*n)
            trace = first[:k] if missing else first
            if retry:
                trace += "/" + ("1"*k + "2"*(2*n-k) if exhausted else "1"*(2*n))
            assert (row["status"], row["generations"]) == (status, trace), row
            assert opens == len(trace.replace("/", "")) and pins == int(held)
            assert mixed == sum(len(set(t)) > 1 for t in trace.split("/"))
            assert last == int(k > 0) + exhausted
            want = {"deny": k % 2 if mode == "live" else 0,
                    "permit": n,
                    "revoke": n if held or not k else (0 if retry else k//2)}[case]
            assert permits == (want if status == "ok" else 0), row
            groups[n, case, load, mode].update(
                batches=1, requests=n, opens=opens, pins=pins, mixed_attempts=mixed,
                failed=status != "ok", impossible=permits if case == "deny" else 0,
                lost=n-permits if case == "permit" else 0,
                stale=permits if case == "revoke" and last else 0)
    assert not expected and len(groups) == 108
    with (OUT / "summary.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["n", "case", "load", "mode", *next(iter(groups.values()))])
        for key, counts in sorted(groups.items()):
            writer.writerow([*key, *counts.values()])
    return groups


def chart(groups):
    svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="960" height="470" viewBox="0 0 960 470">',
           '<rect width="960" height="470" fill="#f6f7f3"/>',
           '<g font-family="DejaVu Sans, sans-serif" fill="#132d3c">',
           '<text x="34" y="50" font-size="29" font-weight="bold">What goes wrong during a policy switch?</text>',
           '<text x="35" y="84" font-size="17">32 requests per batch · 63 forced cuts · 2,016 decisions per cell</text>']
    for j, (case, load, metric, title) in enumerate([
            ("deny", "single", "impossible", "Unintended permits"),
            ("revoke", "single", "stale", "Stale permits"),
            ("permit", "double", "lost", "Lost permits"),
            ("permit", "purge", "lost", "Lost permits")]):
        x = 140+200*j
        svg.append(f'<text x="{x}" y="141" font-size="16" font-weight="bold">{title}</text>')
        label = dict(single="One switch", double="Retry interrupted", purge="Old files deleted")[load]
        svg.append(f'<text x="{x}" y="165" font-size="15">{label}</text>')
        for i, mode in enumerate(("live", "retry", "pin")):
            cell = groups[32, case, load, mode]
            value = cell[metric]
            y = 217+i*74
            if not j:
                svg.append(f'<text x="35" y="{y}" font-size="19">{mode.title()}</text>')
            svg.append(f'<text x="{x}" y="{y}" font-size="23">{value:,}</text>')
            for width, color in [(164, "#dce4e3"), (164*value/cell["requests"], "#b2462d")]:
                svg.append(f'<rect x="{x}" y="{y+10}" width="{width:.3f}" height="9" fill="{color}"/>')
    svg.append('<text x="35" y="436" font-size="15">Fewer errors is better. Each column uses a separate synthetic fixture. These are counts, not traffic rates.</text></g></svg>')
    (OUT / "outcomes.svg").write_text("\n".join(svg)+"\n")


if __name__ == "__main__":
    chart(analyze())
