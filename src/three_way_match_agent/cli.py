"""CLI entrypoint for the three-way match scaffold."""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from datetime import datetime
from pathlib import Path

from .config import load_config
from .parsers.document_parser import parse_documents
from .services.three_way_match import ThreeWayMatchService


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run header-level three-way matching for PoC data.")
    parser.add_argument(
        "command",
        choices=["validate-config", "run-sample", "run-json-dir"],
    )
    parser.add_argument("--input-dir", default="tests/fixtures")
    parser.add_argument("--output-dir", default="workspace/output")
    parser.add_argument(
        "--report-format",
        choices=["json", "markdown"],
        default="json",
    )
    parser.add_argument("--batch-id", default=None)
    return parser


def validate_config() -> int:
    config = load_config()
    print(
        json.dumps(
            {
                "freee_base_url": config.freee.base_url,
                "freee_company_id": config.freee.company_id,
                "kintone_base_url": config.kintone.base_url,
                "kintone_app_id": config.kintone.app_id,
                "evidence_dir": str(config.evidence_dir),
                "timezone": config.timezone,
            },
            ensure_ascii=False,
            indent=2,
        )
    )
    return 0


def _load_fixture_documents(input_dir: Path) -> list[dict]:
    payloads: list[dict] = []
    for path in sorted(input_dir.glob("*.json")):
        if path.name == "expected_match_results.json":
            continue
        content = json.loads(path.read_text(encoding="utf-8"))
        if isinstance(content, list):
            payloads.extend(content)
        else:
            payloads.append(content)
    return payloads


def _save_results(
    results: list,
    output_dir: Path,
    report_format: str,
    batch_id: str | None,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    batch_suffix = f"_{batch_id}" if batch_id else ""

    match_results_dir = output_dir / "match_results"
    match_results_dir.mkdir(parents=True, exist_ok=True)

    results_file = match_results_dir / f"match_{timestamp}{batch_suffix}.json"
    results_data = [asdict(r) for r in results]
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(results_data, f, ensure_ascii=False, indent=2, default=str)

    status_counts: dict[str, int] = {}
    for r in results:
        status_counts[r.status] = status_counts.get(r.status, 0) + 1

    if report_format == "markdown":
        reports_dir = output_dir / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        report_file = reports_dir / f"report_{timestamp}{batch_suffix}.md"
        lines = [
            "# 3点照合レポート",
            "",
            f"- 実行日時: {timestamp}",
            f"- バッチID: {batch_id or 'N/A'}",
            f"- 処理件数: {len(results)}",
            "",
            "## ステータス別集計",
            "",
        ]
        for status, count in sorted(status_counts.items()):
            lines.append(f"- {status}: {count}")
        lines.append("")
        lines.append("## 詳細結果")
        lines.append("")
        for r in results:
            lines.append(f"### {r.bundle_key}")
            lines.append(f"- ステータス: {r.status}")
            lines.append(f"- 信頼度: {r.confidence:.2f}")
            if r.reasons:
                lines.append(f"- 理由: {', '.join(r.reasons)}")
            lines.append("")
        with open(report_file, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
    else:
        reports_dir = output_dir / "reports"
        reports_dir.mkdir(parents=True, exist_ok=True)
        report_file = reports_dir / f"report_{timestamp}{batch_suffix}.json"
        report_data = {
            "timestamp": timestamp,
            "batch_id": batch_id,
            "total_count": len(results),
            "status_counts": status_counts,
            "results": results_data,
        }
        with open(report_file, "w", encoding="utf-8") as f:
            json.dump(report_data, f, ensure_ascii=False, indent=2, default=str)

    print(f"Results saved to: {results_file}")
    print(f"Report saved to: {report_file}")


def run_sample(input_dir: Path, output_dir: Path, report_format: str, batch_id: str | None) -> int:
    documents = parse_documents(_load_fixture_documents(input_dir))
    results = ThreeWayMatchService().run(documents)
    _save_results(results, output_dir, report_format, batch_id)
    print(
        json.dumps(
            [asdict(result) for result in results],
            ensure_ascii=False,
            indent=2,
            default=str,
        )
    )
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.command == "validate-config":
        return validate_config()
    if args.command in {"run-sample", "run-json-dir"}:
        return run_sample(
            Path(args.input_dir),
            Path(args.output_dir),
            args.report_format,
            args.batch_id,
        )
    parser.print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
