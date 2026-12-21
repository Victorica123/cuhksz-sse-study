"""Create a balanced plan for ten sessions, four labels and three slots."""
import argparse
import csv
import random
import re
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

LABELS = ("empty", "nut", "washer", "screw")
IDS = {
    "train": (1, 2, 3),
    "val": (4,),
    "test": (5, 6),
}


def placements(capture_dir=Path("captures"), per_session=40, first_session=1):
    rng = random.Random(6053)
    part_usage = Counter()
    for index in range(10):
        session = first_session + index
        split = "train" if index < 6 else "val" if index < 8 else "test"
        pattern = []
        for _ in range(per_session // 4):
            order = list(range(4))
            rng.shuffle(order)
            pattern.extend(tuple(order[(i+j) % 4] for j in range(3)) for i in range(4))
        rng.shuffle(pattern)
        for n, labels in enumerate(pattern, 1):
            frame = f"S{session:02d}P{n:03d}"
            for slot, cls in zip("ABC", labels):
                if cls:
                    ids = IDS[split]
                    unit = ids[part_usage[split, cls] % len(ids)]
                    part_usage[split, cls] += 1
                    part = f"{LABELS[cls]}_{unit:02d}"
                else:
                    part = ""
                yield dict(
                    frame_id=frame, session_id=f"S{session:02d}", split=split,
                    slot=slot, class_id=cls, label=LABELS[cls], part_id=part,
                    light="L0" if index % 2 == 0 else "L1",
                    pose=rng.choice(("center", "left", "right", "up", "down")) if cls else "",
                    angle_deg=rng.choice((0, 30, 60, 90, 120, 150)) if cls else "",
                    path=(capture_dir / f"{frame}{slot}.PGM").as_posix(),
                )


def fill_session(captured, candidates, capture_dir):
    slots = "ABC"
    counts = Counter((row["slot"], int(row["class_id"])) for row in captured)
    remaining = tuple(5 - counts[slot, label] for slot in slots for label in range(4))
    if min(remaining) < 0:
        raise ValueError("A captured class exceeds the 20-placement session quota")
    choices = [tuple(slots.index(row["slot"]) * 4 + row["class_id"] for row in shot)
               for shot in candidates]

    @lru_cache(maxsize=None)
    def choose(start, needed):
        if not any(needed):
            return ()
        if sum(needed) > 3 * (len(choices) - start):
            return None
        for index in range(start, len(choices)):
            cells = choices[index]
            if all(needed[cell] for cell in cells):
                after = list(needed)
                for cell in cells:
                    after[cell] -= 1
                rest = choose(index + 1, tuple(after))
                if rest is not None:
                    return (index,) + rest
        return None

    selected = choose(0, remaining)
    if selected is None:
        raise ValueError("Could not balance the remaining shots with the captured samples")
    session = captured[0]["session_id"]
    for number, index in enumerate(selected, len(captured) // 3 + 1):
        frame = f"{session}P{number:03d}"
        for row in candidates[index]:
            yield {**row, "frame_id": frame, "path": (capture_dir / f"{frame}{row['slot']}.PGM").as_posix()}


def reuse_sd_trials(rows, capture_dir):
    archive = Path("work/pilot/sd-pilot-plan.csv")
    prior = defaultdict(list)
    with archive.open(newline="", encoding="utf-8-sig") as file:
        for row in csv.DictReader(file):
            image = capture_dir / f"{row['frame_id']}{row['slot']}.PGM"
            if not image.is_file() or not (archive.parent / row["path"]).samefile(image):
                raise ValueError(f"Archived trial image does not match {image}")
            prior[row["session_id"]].append({**row, "path": image.as_posix()})

    remaining = defaultdict(dict)
    for row in placements(capture_dir):
        session, frame = row["session_id"], row["frame_id"]
        if session in prior and int(frame[-3:]) > 10:
            remaining[session].setdefault(frame, []).append(row)

    replacements = {"S31": "S01", "S37": "S07"}
    for row in rows:
        formal_session = row["session_id"]
        if formal_session not in replacements:
            yield row
        elif row["frame_id"].endswith("P001") and row["slot"] == "A":
            session = replacements[formal_session]
            captured = prior[session]
            if len(captured) != 30:
                raise ValueError(f"Expected 10 completed placements for {session}")
            yield from captured
            yield from fill_session(captured, list(remaining[session].values()), capture_dir)


def assign_retakes(rows, record):
    frame_ids = {row["frame_id"] for row in rows}
    replacements = {}
    with record.open(encoding="utf-8-sig", newline="") as file:
        for entry in csv.DictReader(file):
            before, after = entry["original"], entry["replacement"]
            if before not in frame_ids or before in replacements or after in frame_ids or after in replacements.values():
                raise ValueError(f"Invalid or overlapping retake: {before} to {after}")
            if not re.fullmatch(r"S[0-9]{2}P[0-9]{3}", after) or before[:3] != after[:3]:
                raise ValueError(f"Retake must stay in the original session: {before} to {after}")
            replacements[before] = after
    for row in rows:
        after = replacements.get(row["frame_id"])
        if after:
            path = Path(row["path"]).with_name(after + row["slot"] + ".PGM")
            yield {**row, "frame_id": after, "path": path.as_posix()}
        else:
            yield row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--capture-dir", type=Path, default=Path("captures"),
                        help="Directory containing formal PGM files, relative to the project root")
    parser.add_argument("--per-session", type=int, choices=(20, 40), default=40)
    parser.add_argument("--first-session", type=int, choices=range(1, 91), default=1, metavar="SESSION")
    parser.add_argument("--reuse-sd-trials", action="store_true", help="Count the completed S01 and S07 tabletop shots")
    parser.add_argument("--retakes", type=Path, help="CSV mapping original placements to retake IDs")
    parser.add_argument("--single-light", action="store_true", help="Use one lighting condition across all sessions")
    parser.add_argument("--out", type=Path, default=Path("collect_plan.csv"), help="Output plan CSV")
    args = parser.parse_args()
    planned = placements(args.capture_dir, args.per_session, args.first_session)
    if args.reuse_sd_trials:
        if (args.per_session, args.first_session) != (20, 31):
            parser.error("--reuse-sd-trials requires --per-session 20 --first-session 31")
        planned = reuse_sd_trials(planned, args.capture_dir)
    rows = list(planned)
    if args.retakes:
        rows = list(assign_retakes(rows, args.retakes))
    if args.single_light:
        for row in rows:
            row["light"] = "fixed"
    with args.out.open("x", newline="", encoding="utf-8-sig") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"{args.out}: {len(rows)} ROI rows; {len(rows) // 3} distinct placements")
