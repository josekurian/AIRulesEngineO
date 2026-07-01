#!/usr/bin/env python3
"""Run the AIRulesEngineO weekly AI rule maintenance agent."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from rules_engine.ai import WeeklyRuleMaintenanceAgent  # noqa: E402
from rules_engine.catalogs.urf.catalog import DEFAULT_CATALOG_PATH  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalog",
        default=str(DEFAULT_CATALOG_PATH),
        help="Path to the URF catalog to review.",
    )
    parser.add_argument(
        "--output-dir",
        default="reports/weekly-rule-review",
        help="Directory for JSON and Markdown review reports.",
    )
    parser.add_argument(
        "--apply",
        action="store_true",
        help="Append validated proposed rules to the catalog.",
    )
    parser.add_argument(
        "--max-proposed-rules",
        type=int,
        default=8,
        help="Maximum number of rules the AI reviewer may propose.",
    )
    args = parser.parse_args()

    agent = WeeklyRuleMaintenanceAgent()
    result = agent.run(
        catalog_path=Path(args.catalog),
        output_dir=Path(args.output_dir),
        apply_updates=args.apply,
        max_proposed_rules=args.max_proposed_rules,
    )

    print(f"Review status: {result.review.summary.overall_status}")
    print(f"JSON report: {result.report_json_path}")
    print(f"Markdown report: {result.report_markdown_path}")
    if result.updated_catalog_path:
        print(f"Updated catalog: {result.updated_catalog_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
