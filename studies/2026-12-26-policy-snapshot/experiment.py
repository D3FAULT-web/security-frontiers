"""Controlled interleavings on a real Linux filesystem."""
import csv
import json
import os
import shutil
from pathlib import Path
from tempfile import TemporaryDirectory

SIZES = (1, 8, 32)
CASES = ("deny", "permit", "revoke")
MODES = ("live", "retry", "pin")


def publish(root, generation):
    (root / "next").symlink_to(str(generation))
    os.replace(root / "next", root / "current")


def stage(root, case, n):
    for g in range(3):
        directory = root / str(g)
        directory.mkdir()
        role = g % 2
        allowed = {"deny": [1-role], "permit": [0, 1],
                   "revoke": [0, 1] if g == 0 else []}[case]
        for i in range(n):
            for prefix, value in (("r", role), ("a", allowed)):
                (directory / f"{prefix}{i}").write_text(json.dumps([g, value]))
    publish(root, 0)


def read_part(root, name, fd):
    path = root / "current" / name if fd is None else name
    handle = os.open(path, os.O_RDONLY, dir_fd=fd)
    with os.fdopen(handle, "rb") as stream:
        return json.load(stream)


def trial(root, case, n, cut, load, mode):
    publish(root, 0)
    opens = pins = mixed = latest = 0
    trace = []
    status = "exhausted"
    permits = 0
    for attempt in range(2 if mode == "retry" else 1):
        fd = None
        versions, parts = [], []
        try:
            if mode == "pin":
                fd = os.open(root / "current", os.O_RDONLY | os.O_DIRECTORY)
                pins += 1
            for j in range(2*n):
                g, value = read_part(root, f"{'ra'[j%2]}{j//2}", fd)
                opens += 1
                versions.append(g)
                parts.append(value)
                if j+1 == cut and (attempt == 0 or load == "double"):
                    latest += 1
                    publish(root, latest)
                    if load == "purge":
                        shutil.rmtree(root / "0")
        except FileNotFoundError:
            status = "missing"
            break
        finally:
            trace.append("".join(map(str, versions)))
            if fd is not None:
                os.close(fd)
        if len(set(versions)) > 1:
            mixed += 1
            if mode == "retry":
                continue
        permits = sum(role in acl for role, acl in zip(parts[::2], parts[1::2]))
        status = "ok"
        break
    return dict(n=n, case=case, load=load, cut=cut, mode=mode, status=status,
                generations="/".join(trace), latest=latest, opens=opens,
                pins=pins, mixed=mixed, permits=permits)


def run():
    with TemporaryDirectory() as tmp, open("results/raw.csv", "w", newline="") as f:
        root = Path(tmp)
        writer = None
        for n in SIZES:
            for case in CASES:
                stage(root, case, n)
                shutil.copytree(root / "0", root / "backup")
                for k in range(2*n):
                    for load in (("single", "double", "purge") if k else ("quiet",)):
                        for mode in MODES:
                            row = trial(root, case, n, k, load, mode)
                            if writer is None:
                                writer = csv.DictWriter(f, row, lineterminator="\n")
                                writer.writeheader()
                            writer.writerow(row)
                            if load == "purge":
                                shutil.copytree(root / "backup", root / "0")
                shutil.rmtree(root / "backup")
                for g in range(3):
                    shutil.rmtree(root / str(g))


if __name__ == "__main__":
    run()
