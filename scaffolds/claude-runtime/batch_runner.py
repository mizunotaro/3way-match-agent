"""Batch runner for three-way matching workflow."""

from __future__ import annotations

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Any

from .config_loader import load_runtime_config
from .result_writer import ResultWriter

logger = logging.getLogger(__name__)


class BatchRunner:
    def __init__(self, config_dir: Path | None = None):
        self.config = load_runtime_config(config_dir)
        self.result_writer = ResultWriter(
            match_result_dir=self.config.output_paths.match_result_dir,
            review_queue_dir=self.config.output_paths.review_queue_dir,
            report_dir=self.config.output_paths.report_dir,
            log_dir=self.config.output_paths.log_dir,
        )
        self.batch_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    def run_from_json_files(self, input_dir: Path) -> list[dict[str, Any]]:
        payloads: list[dict] = []
        input_path = Path(input_dir)
        if not input_path.exists():
            logger.warning(f"Input directory does not exist: {input_path}")
            return payloads
        json_files = sorted(input_path.glob("*.json"))
        for json_file in json_files:
            try:
                content = json.loads(json_file.read_text(encoding="utf-8"))
                if isinstance(content, list):
                    payloads.extend(content)
                else:
                    payloads.append(content)
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse {json_file}: {e}")
                continue
        logger.info(f"Loaded {len(payloads)} documents from {input_dir}")
        return payloads

    def run_matching_workflow(
        self,
        evidence_dir: Path,
        freee_export_dir: Path,
        kintone_export_dir: Path,
    ) -> dict[str, Any]:
        all_documents = []
        if Path(evidence_dir).exists():
            all_documents.extend(self.run_from_json_files(evidence_dir))
        if Path(freee_export_dir).exists():
            all_documents.extend(self.run_from_json_files(freee_export_dir))
        if Path(kintone_export_dir).exists():
            all_documents.extend(self.run_from_json_files(kintone_export_dir))
        logger.info(f"Total documents loaded: {len(all_documents)}")
        return {"documents": all_documents, "count": len(all_documents)}


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description="Batch runner for 3-way matching")
    parser.add_argument(
        "--config-dir",
        "-c",
        default=Path("./config"),
        help="Configuration directory path",
    )
    parser.add_argument(
        "--batch-id",
        "-b",
        default=None,
        help="Batch identifier",
    )
    args = parser.parse_args()
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )
    runner = BatchRunner(Path(args.config_dir))
    runner.run_matching_workflow(
        evidence_dir=Path("./workspace/input/evidence"),
        freee_export_dir=Path("./workspace/input/freee_exports"),
        kintone_export_dir=Path("./workspace/input/kintone_exports"),
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
