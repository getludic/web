"""Turn the output of the Ludic benchmarks into the data of the Performance page.

Run the benchmarks from https://github.com/getludic/ludic/tree/main/benchmarks
at least twice and save what each run prints. Then call this script with the
Python that ran them, because it reads the versions of the libraries from there::

    path/to/ludic/.venv/bin/python scripts/save_benchmarks.py \
        --commit "$(git -C path/to/ludic rev-parse HEAD)" run1.txt run2.txt run3.txt

It keeps the run with the lowest times and the largest difference between the runs.
"""

import argparse
import json
import platform
import re
import subprocess
from datetime import date
from importlib.metadata import version
from pathlib import Path

DATA_FILE = Path(__file__).parent.parent / "web" / "data" / "benchmarks.json"

# The names in the output of the benchmarks and the packages to read versions from.
PACKAGES = {
    "ludic": None,
    "compiled": None,
    "handwritten": "markupsafe",
    "jinja2": "jinja2",
    "django": "django",
    "minijinja": "minijinja",
    "simple_html": "simple-html",
    "htpy": "htpy",
    "fasthtml": "python-fasthtml",
}

# Older versions of the benchmarks do not have these.
OPTIONAL = {"django"}

type Times = dict[str, dict[str, float]]
"""Microseconds of building and rendering together, by case and variant."""


def parse_run(output: str) -> Times:
    times: Times = {}
    for section in re.split(r"^### ", output, flags=re.M)[1:]:
        case, _, rest = section.partition("\n")
        rows = re.findall(
            r"^\| (\w+) \| [\d.,]+ \| [\d.,]+ \| ([\d.,]+) \|", rest, re.M
        )
        times[case.strip()] = {name: float(us.replace(",", "")) for name, us in rows}
        names = times[case.strip()].keys()
        if missing := PACKAGES.keys() - OPTIONAL - names:
            raise SystemExit(f"{case}: no times of {', '.join(sorted(missing))}")
        if unknown := names - PACKAGES.keys():
            raise SystemExit(f"{case}: unknown names {', '.join(sorted(unknown))}")
    if not times:
        raise SystemExit("This is not the output of the benchmarks")
    if len({frozenset(case) for case in times.values()}) > 1:
        raise SystemExit("Some libraries are not in all cases")
    return times


def get_slowness(run: Times, reference: Times) -> float:
    """Sum the times relative to another run, so that short ones count as much."""
    return sum(
        time / reference[case][name]
        for case, times in run.items()
        for name, time in times.items()
    )


def get_largest_difference(runs: list[Times]) -> float:
    """Get how much slower the slowest run is than the fastest one, at most.

    The benchmarks print tenths of a microsecond, so the difference of times below
    one microsecond would be mostly rounding.
    """
    return max(
        max(values) / min(values) - 1
        for case, variants in runs[0].items()
        for name in variants
        for values in [[run[case][name] for run in runs]]
        if min(values) >= 1
    )


def get_computer() -> str:
    if platform.system() != "Darwin":
        return f"{platform.processor() or platform.machine()}, {platform.system()}"
    chip = subprocess.run(  # noqa: S603
        ["/usr/sbin/sysctl", "-n", "machdep.cpu.brand_string"],
        capture_output=True,
        text=True,
        check=True,
    ).stdout.strip()
    return f"{chip}, macOS {platform.mac_ver()[0]}"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("runs", nargs="+", type=Path)
    parser.add_argument("--commit", required=True, help="the commit of Ludic")
    parser.add_argument("--date", default=date.today().isoformat())
    args = parser.parse_args()

    runs = [parse_run(path.read_text()) for path in args.runs]
    measured = runs[0]["table"].keys()
    if any(run["table"].keys() != measured for run in runs):
        raise SystemExit("The runs do not have the same libraries")
    data = {
        "date": args.date,
        "computer": get_computer(),
        "python": platform.python_version(),
        "ludic_commit": args.commit,
        "versions": {
            name: version(package)
            for name, package in PACKAGES.items()
            if package and name in measured
        },
        "runs": len(runs),
        "largest_difference": round(get_largest_difference(runs), 3),
        "times_us": min(runs, key=lambda run: get_slowness(run, runs[0])),
    }
    DATA_FILE.write_text(json.dumps(data, indent=2) + "\n")
    print(f"Saved {DATA_FILE}, the runs differ by {data['largest_difference']:.1%}")


if __name__ == "__main__":
    main()
