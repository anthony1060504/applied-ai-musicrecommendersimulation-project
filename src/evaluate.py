"""Reproducible fixture checks; --live separately measures actual Gemini responses."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from .interpreter import (
    PROMPT_VERSION, GeminiInterpreter, InterpretationFailure, interpret_request,
)
from .profiles import PRESETS
from .recommender import load_songs
from .workflow import ROOT, confirmed_recommendations


class FixtureInterpreter:
    """A recorded synthetic response, never used by the application."""

    def __init__(self, case: dict):
        self.case = case

    def generate(self, request: str, context: str) -> str:
        if "failure" in self.case:
            raise InterpretationFailure(self.case["failure"])
        raw = self.case["response"]
        return raw if isinstance(raw, str) else json.dumps(raw)


def summarize_events(path: Path) -> dict:
    """Aggregate local outcomes without copying raw records into the report."""
    counts = {name: 0 for name in ("interpretation", "fallback", "confirmation", "validation", "ranking")}
    failed_validations = confirmations = corrections = ignored = 0
    with path.open(encoding="utf-8") as stream:
        for line in stream:
            try:
                row = json.loads(line)
            except ValueError:
                ignored += 1
                continue
            if (not isinstance(row, dict) or not isinstance(row.get("event"), str)
                    or row["event"] not in counts or type(row.get("success")) is not bool
                    or type(row.get("corrected")) is not bool):
                ignored += 1
                continue
            counts[row["event"]] += 1
            if row["event"] == "validation" and not row["success"]:
                failed_validations += 1
            if row["event"] == "confirmation" and row["success"]:
                confirmations += 1
                corrections += int(row["corrected"])
    return {"event_counts": counts, "failed_validations": failed_validations,
            "successful_confirmations": confirmations, "ai_preset_corrections": corrections,
            "ignored_records": ignored,
            "note": "Counts are events, not unique users or measured AI accuracy. Corrections compare a confirmed profile with its original AI preset, when available."}


def evaluate(*, live: bool = False, repeats: int = 1) -> dict:
    cases = json.loads((ROOT / "data" / "evaluation_cases.json").read_text(encoding="utf-8"))
    songs = load_songs(str(ROOT / "data" / "songs.csv"))
    provider = GeminiInterpreter() if live else None
    rows = []
    for case in cases:
        if live and not case["live"]:
            continue
        for repeat in range(1, repeats + 1):
            start = perf_counter()
            result = interpret_request(case["input"], case.get("context", ""),
                                       provider if provider is not None else FixtureInterpreter(case))
            elapsed = round(perf_counter() - start, 3)
            preset_id = result.proposal.preset_id if result.proposal else None
            passed = result.code in case["expected_codes"] and preset_id in case["expected_presets"]
            ranking = []
            if result.ready and preset_id is not None:
                # The test harness explicitly simulates confirmation, not a real human review.
                ranking = confirmed_recommendations(
                    PRESETS[preset_id].preferences.model_dump(), songs, confirmed=True, k=3,
                )
            rows.append({
                "case": case["id"], "category": case["category"], "input": case["input"],
                "context": case.get("context", ""), "repeat": repeat,
                "expected_codes": case["expected_codes"], "expected_presets": case["expected_presets"],
                "actual_code": result.code, "preset_id": preset_id, "passed": passed,
                "seconds": elapsed,
                "proposal": result.proposal.model_dump() if result.proposal else None,
                "top_songs_after_simulated_confirmation": [
                    {"title": song["title"], "score": round(score, 2), "explanation": reason}
                    for song, score, reason in ranking
                ],
            })
    consistent = sum(
        len({(row["actual_code"], row["preset_id"]) for row in rows if row["case"] == case_id}) == 1
        for case_id in {row["case"] for row in rows}
    )
    return {
        "mode": "live_gemini" if live else "synthetic_fixtures",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model": provider.model if provider else None, "prompt_version": PROMPT_VERSION,
        "repeats": repeats, "passed": sum(1 for row in rows if row["passed"]), "total": len(rows),
        "consistent_cases": consistent if live and repeats > 1 else None,
        "interpretation_quality_measured": live,
        "note": "Fixture results test software handling, not Gemini understanding. Live results use a small authored rubric, not human satisfaction or comprehensive safety evaluation.",
        "results": rows,
    }


def write_report(report: dict, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    stem = "live_evaluation" if report["mode"] == "live_gemini" else "offline_evaluation"
    (output / f"{stem}.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    lines = ["# Reliability evaluation", "", f"Mode: **{report['mode']}**", "",
             f"Result: **{report['passed']} / {report['total']} checks passed**.", "",
             report["note"], "", "Confirmation in these tests is simulated by the harness.", "",
             "| Case | Attempt | Expected code / preset | Actual code / preset | Result |",
             "| --- | --- | --- | --- | --- |"]
    for row in report["results"]:
        expected = ", ".join(row["expected_codes"]) + " / " + ", ".join(str(p) for p in row["expected_presets"])
        lines.append(f"| {row['case']} | {row['repeat']} | {expected} | {row['actual_code']} / {row['preset_id']} | {'Pass' if row['passed'] else 'Fail'} |")
    if report.get("event_summary") is not None:
        summary = report["event_summary"]
        lines.extend(["", "## Local event summary", "", summary["note"], "",
                      "```json", json.dumps(summary, indent=2), "```"])
    (output / f"{stem}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--live", action="store_true", help="Send authored test requests to Gemini; may incur charges.")
    parser.add_argument("--repeats", type=int, default=1)
    parser.add_argument("--output", type=Path, default=ROOT / "reports")
    parser.add_argument("--events", type=Path, help="Optional local JSONL event file to summarize.")
    args = parser.parse_args()
    if not 1 <= args.repeats <= 5:
        parser.error("--repeats must be between 1 and 5")
    if args.live:
        import os
        if not os.getenv("GEMINI_API_KEY", "").strip():
            parser.error("Set GEMINI_API_KEY locally before running --live. No calls were made.")
    report = evaluate(live=args.live, repeats=args.repeats)
    if args.events:
        try:
            report["event_summary"] = summarize_events(args.events)
        except OSError:
            parser.error("The event file could not be read. Check the supplied path.")
    write_report(report, args.output)
    print(f"{report['mode']}: {report['passed']}/{report['total']} passed; reports in {args.output}")
    raise SystemExit(0 if report["passed"] == report["total"] else 1)


if __name__ == "__main__":
    main()
