#!/usr/bin/env python3
"""Generate continuous AIRulesEngineO rule health and improvement reports."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import UTC, datetime
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from rules_engine.catalogs.urf.catalog import DEFAULT_CATALOG_PATH, URFCatalog  # noqa: E402
from rules_engine.monitoring import run_continuous_rule_monitor  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--catalog",
        default=str(DEFAULT_CATALOG_PATH),
        help="Path to the URF catalog to monitor.",
    )
    parser.add_argument(
        "--output-dir",
        default="reports/rule-monitor",
        help="Directory for JSON and Markdown monitor reports.",
    )
    parser.add_argument(
        "--max-proposals",
        type=int,
        default=25,
        help="Maximum number of improvement proposals to include.",
    )
    parser.add_argument(
        "--no-docx",
        action="store_true",
        help="Skip the dated Word report and only write JSON and Markdown.",
    )
    args = parser.parse_args()

    catalog = URFCatalog.load(args.catalog)
    run, health, research_updates, proposals = run_continuous_rule_monitor(
        catalog,
        max_proposals=args.max_proposals,
    )
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(UTC).strftime("%Y%m%dT%H%M%SZ")
    payload = {
        "run": run.model_dump(mode="json"),
        "health": [record.model_dump(mode="json") for record in health],
        "research_updates": [record.model_dump(mode="json") for record in research_updates],
        "proposals": [record.model_dump(mode="json") for record in proposals],
    }
    json_path = output_dir / f"rule-monitor-{stamp}.json"
    markdown_path = output_dir / f"rule-monitor-{stamp}.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    markdown_path.write_text(_markdown_report(payload), encoding="utf-8")
    docx_path = None
    if not args.no_docx:
        docx_path = output_dir / f"AIRulesEngineO-Rule-Monitor-{datetime.now(UTC).strftime('%Y-%m-%d-%H%M')}.docx"
        _write_docx_report(payload, docx_path)

    print(f"Monitor status: {run.summary}")
    print(f"JSON report: {json_path}")
    print(f"Markdown report: {markdown_path}")
    if docx_path is not None:
        print(f"Word report: {docx_path}")
    return 0


def _markdown_report(payload: dict) -> str:
    run = payload["run"]
    health = payload["health"]
    proposals = payload["proposals"]
    research_updates = payload["research_updates"]
    lines = [
        "# Continuous Rule Monitor Report",
        "",
        f"- Run ID: `{run['run_id']}`",
        f"- Created: `{run['created_at']}`",
        f"- Catalog rules: {run['catalog_rule_count']}",
        f"- Healthy: {run['healthy_count']}",
        f"- Needs review: {run['needs_review_count']}",
        f"- Stale: {run['stale_count']}",
        f"- Broken: {run['broken_count']}",
        f"- Proposals: {run['proposal_count']}",
        "",
        "## Research Sources",
        "",
    ]
    for update in research_updates:
        lines.append(f"- [{update['title']}]({update['source_url']}): {update['recommendation']}")
    lines.extend(["", "## Highest Priority Findings", ""])
    for record in health[:20]:
        lines.append(
            f"- `{record['universal_rule_id']}` ({record['status']}, score {record['score']}): "
            f"{record['recommended_action']}"
        )
    lines.extend(["", "## Improvement Proposals", ""])
    for proposal in proposals:
        lines.append(
            f"- `{proposal['proposal_id']}` {proposal['priority']}: {proposal['title']} - "
            f"{proposal['proposed_change']}"
        )
    lines.append("")
    return "\n".join(lines)


def _write_docx_report(payload: dict, path: Path) -> None:
    document = Document()
    _configure_document(document)
    run = payload["run"]
    health = payload["health"]
    proposals = payload["proposals"]
    research_updates = payload["research_updates"]

    title = document.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    title_run = title.add_run("AIRulesEngineO Continuous Rule Monitor")
    title_run.bold = True
    title_run.font.name = "Calibri"
    title_run.font.size = Pt(20)
    title_run.font.color.rgb = RGBColor(31, 77, 120)

    subtitle = document.add_paragraph()
    subtitle_run = subtitle.add_run(f"Weekly report generated {run['created_at']}")
    subtitle_run.font.name = "Calibri"
    subtitle_run.font.size = Pt(10)
    subtitle_run.font.color.rgb = RGBColor(89, 89, 89)

    _add_heading(document, "Executive Summary", level=1)
    _add_body(
        document,
        f"{run['summary']} The monitor checked {run['catalog_rule_count']} catalog rules, "
        f"created {run['proposal_count']} improvement proposals, and linked "
        f"{run['research_update_count']} current research sources.",
    )
    _add_metric_table(
        document,
        [
            ("Healthy", run["healthy_count"]),
            ("Needs review", run["needs_review_count"]),
            ("Stale", run["stale_count"]),
            ("Broken", run["broken_count"]),
            ("Proposals", run["proposal_count"]),
        ],
    )

    _add_heading(document, "Research Sources", level=1)
    for update in research_updates:
        paragraph = document.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.space_after = Pt(4)
        run_text = paragraph.add_run(update["title"])
        run_text.bold = True
        paragraph.add_run(f": {update['recommendation']} Source: {update['source_url']}")

    _add_heading(document, "Highest Priority Findings", level=1)
    finding_rows = [
        [
            record["universal_rule_id"],
            f"{_label(record['status'])} ({record['score']})",
            record["rule_type"],
            record["recommended_action"],
        ]
        for record in health[:20]
    ]
    _add_table(
        document,
        ["Rule", "Status / score", "Domain", "Recommended action"],
        finding_rows,
        [0.95, 1.15, 1.35, 4.05],
    )

    _add_heading(document, "Improvement Proposals", level=1)
    proposal_rows = [
        [
            proposal["priority"],
            proposal["status"],
            proposal["universal_rule_id"],
            proposal["title"],
            proposal["proposed_change"],
        ]
        for proposal in proposals[:25]
    ]
    _add_table(
        document,
        ["Priority", "Status", "Rule", "Proposal", "Proposed change"],
        proposal_rows,
        [0.95, 0.9, 0.95, 2.1, 2.6],
    )

    _add_heading(document, "Operating Cadence", level=1)
    for item in [
        "Run this monitor weekly and review stale or broken rules first.",
        "Use proposals as review candidates; do not mutate the production catalog without approval.",
        "Refresh OpenAITuning and SecurityTuning evidence when official OpenAI, NIST, OWASP, CSA, ISO, SOC 2, or regulatory guidance changes.",
        "Require zero broken rules before high-impact agent rollout.",
    ]:
        paragraph = document.add_paragraph(style="List Bullet")
        paragraph.paragraph_format.space_after = Pt(4)
        paragraph.add_run(item)

    document.save(path)


def _configure_document(document: Document) -> None:
    section = document.sections[0]
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1)
    section.right_margin = Inches(1)
    styles = document.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10
    for style_name in ("Heading 1", "Heading 2"):
        style = styles[style_name]
        style.font.name = "Calibri"
        style.font.color.rgb = RGBColor(46, 116, 181)
        style.font.bold = True
    styles["Heading 1"].font.size = Pt(16)
    styles["Heading 2"].font.size = Pt(13)


def _add_heading(document: Document, text: str, *, level: int) -> None:
    paragraph = document.add_heading(text, level=level)
    paragraph.paragraph_format.space_before = Pt(12 if level == 1 else 8)
    paragraph.paragraph_format.space_after = Pt(6)


def _add_body(document: Document, text: str) -> None:
    paragraph = document.add_paragraph(text)
    paragraph.paragraph_format.space_after = Pt(8)


def _add_metric_table(document: Document, metrics: list[tuple[str, int]]) -> None:
    table = document.add_table(rows=1, cols=len(metrics))
    table.style = "Table Grid"
    table.autofit = False
    for idx, (label, value) in enumerate(metrics):
        cell = table.rows[0].cells[idx]
        cell.width = Inches(1.3)
        _shade_cell(cell, "F2F4F7")
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        value_run = paragraph.add_run(str(value))
        value_run.bold = True
        value_run.font.size = Pt(14)
        paragraph.add_run(f"\n{label}")
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    document.add_paragraph()


def _add_table(
    document: Document,
    headers: list[str],
    rows: list[list[str]],
    widths_inches: list[float],
) -> None:
    table = document.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False
    _set_table_width(table, sum(widths_inches))
    for idx, header in enumerate(headers):
        cell = table.rows[0].cells[idx]
        cell.width = Inches(widths_inches[idx])
        _shade_cell(cell, "F2F4F7")
        paragraph = cell.paragraphs[0]
        paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = paragraph.add_run(header)
        run.bold = True
        run.font.size = Pt(9)
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].width = Inches(widths_inches[idx])
            cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            paragraph = cells[idx].paragraphs[0]
            paragraph.paragraph_format.space_after = Pt(2)
            text_run = paragraph.add_run(_label(str(value)))
            text_run.font.size = Pt(9)
    document.add_paragraph()


def _set_table_width(table, width_inches: float) -> None:
    table_pr = table._tbl.tblPr
    existing = table_pr.find(qn("w:tblW"))
    if existing is not None:
        table_pr.remove(existing)
    table_width = OxmlElement("w:tblW")
    table_width.set(qn("w:type"), "dxa")
    table_width.set(qn("w:w"), str(int(width_inches * 1440)))
    table_pr.append(table_width)


def _shade_cell(cell, fill: str) -> None:
    cell_pr = cell._tc.get_or_add_tcPr()
    shading = OxmlElement("w:shd")
    shading.set(qn("w:fill"), fill)
    cell_pr.append(shading)


def _label(value: str) -> str:
    return value.replace("_", " ")


if __name__ == "__main__":
    raise SystemExit(main())
