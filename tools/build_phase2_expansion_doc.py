from __future__ import annotations

from datetime import date
from pathlib import Path

from docx import Document
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "AIRulesEngineO_Phase_2_Project_Expansion_Implementation_Plan.docx"

BLUE = RGBColor(46, 116, 181)
DARK_BLUE = RGBColor(31, 77, 120)
MUTED = RGBColor(90, 98, 110)
BLACK = RGBColor(0, 0, 0)
FILL_GRAY = "F2F4F7"
FILL_BLUE = "E8EEF5"
BORDER = "B8C2CC"


def set_cell_shading(cell, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def set_cell_margins(cell, top=80, start=120, bottom=80, end=120) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), str(v))
        node.set(qn("w:type"), "dxa")


def set_table_borders(table, color=BORDER, size="6") -> None:
    tbl_pr = table._tbl.tblPr
    borders = tbl_pr.first_child_found_in("w:tblBorders")
    if borders is None:
        borders = OxmlElement("w:tblBorders")
        tbl_pr.append(borders)
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        tag = f"w:{edge}"
        node = borders.find(qn(tag))
        if node is None:
            node = OxmlElement(tag)
            borders.append(node)
        node.set(qn("w:val"), "single")
        node.set(qn("w:sz"), size)
        node.set(qn("w:space"), "0")
        node.set(qn("w:color"), color)


def set_table_width(table, widths):
    table.autofit = False
    for row in table.rows:
        for idx, width in enumerate(widths):
            cell = row.cells[idx]
            cell.width = Inches(width)
            tc_pr = cell._tc.get_or_add_tcPr()
            tc_w = tc_pr.find(qn("w:tcW"))
            if tc_w is None:
                tc_w = OxmlElement("w:tcW")
                tc_pr.append(tc_w)
            tc_w.set(qn("w:w"), str(int(width * 1440)))
            tc_w.set(qn("w:type"), "dxa")


def prevent_row_split(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = tr_pr.find(qn("w:cantSplit"))
    if cant_split is None:
        tr_pr.append(OxmlElement("w:cantSplit"))


def repeat_table_header(row) -> None:
    tr_pr = row._tr.get_or_add_trPr()
    tbl_header = tr_pr.find(qn("w:tblHeader"))
    if tbl_header is None:
        tbl_header = OxmlElement("w:tblHeader")
        tr_pr.append(tbl_header)
    tbl_header.set(qn("w:val"), "true")


def set_run(run, size=11, color=BLACK, bold=None, italic=None):
    run.font.name = "Calibri"
    run._element.rPr.rFonts.set(qn("w:ascii"), "Calibri")
    run._element.rPr.rFonts.set(qn("w:hAnsi"), "Calibri")
    run.font.size = Pt(size)
    run.font.color.rgb = color
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic


def add_para(doc, text="", style=None, size=11, color=BLACK, bold=False, italic=False, after=6, before=0, align=None):
    p = doc.add_paragraph(style=style)
    p.paragraph_format.space_before = Pt(before)
    p.paragraph_format.space_after = Pt(after)
    p.paragraph_format.line_spacing = 1.10
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        set_run(r, size=size, color=color, bold=bold, italic=italic)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.167
        r = p.add_run(item)
        set_run(r)


def add_numbered(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.167
        r = p.add_run(item)
        set_run(r)


def add_heading(doc, text, level=1):
    p = doc.add_heading(text, level=level)
    if level == 1:
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(8)
    elif level == 2:
        p.paragraph_format.space_before = Pt(12)
        p.paragraph_format.space_after = Pt(6)
    else:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
    for r in p.runs:
        set_run(r, size={1: 16, 2: 13}.get(level, 12), color=BLUE if level < 3 else DARK_BLUE, bold=True)
    return p


def add_table(doc, headers, rows, widths, header_fill=FILL_GRAY):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_ALIGN_PARAGRAPH.LEFT
    hdr = table.rows[0].cells
    repeat_table_header(table.rows[0])
    prevent_row_split(table.rows[0])
    for i, h in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(h)
        set_run(r, size=10.5, color=BLACK, bold=True)
        set_cell_shading(hdr[i], header_fill)
        set_cell_margins(hdr[i])
        hdr[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    for row in rows:
        table_row = table.add_row()
        prevent_row_split(table_row)
        cells = table_row.cells
        for i, value in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.10
            r = p.add_run(value)
            set_run(r, size=10)
            set_cell_margins(cells[i])
            cells[i].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_table_width(table, widths)
    set_table_borders(table)
    add_para(doc, "", after=4)
    return table


def add_callout(doc, title, body):
    table = doc.add_table(rows=1, cols=1)
    table.style = "Table Grid"
    cell = table.cell(0, 0)
    set_cell_shading(cell, FILL_BLUE)
    set_cell_margins(cell, top=120, bottom=120, start=160, end=160)
    p = cell.paragraphs[0]
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(title)
    set_run(r, size=10.5, color=DARK_BLUE, bold=True)
    p2 = cell.add_paragraph()
    p2.paragraph_format.space_after = Pt(0)
    r2 = p2.add_run(body)
    set_run(r2, size=10)
    set_table_width(table, [6.5])
    set_table_borders(table, color="9FB3C8")
    add_para(doc, "", after=4)


def configure_styles(doc):
    sec = doc.sections[0]
    sec.top_margin = sec.bottom_margin = sec.left_margin = sec.right_margin = Inches(1)
    sec.header_distance = sec.footer_distance = Inches(0.492)
    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.10
    for name, size, color in (
        ("Heading 1", 16, BLUE),
        ("Heading 2", 13, BLUE),
        ("Heading 3", 12, DARK_BLUE),
    ):
        st = styles[name]
        st.font.name = "Calibri"
        st.font.size = Pt(size)
        st.font.bold = True
        st.font.color.rgb = color


def metadata_rows(doc):
    rows = [
        ("Prepared for:", "AIRulesEngineO Phase Two Expansion"),
        ("Role:", "Oracle Enterprise Architect / AI Supervisor Program Design"),
        ("Date:", date.today().strftime("%B %d, %Y")),
        ("Status:", "Implementation planning baseline; execution gated by governance approvals"),
    ]
    for label, value in rows:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        r1 = p.add_run(label + " ")
        set_run(r1, bold=True)
        r2 = p.add_run(value)
        set_run(r2)


def build():
    doc = Document()
    configure_styles(doc)
    sec = doc.sections[0]
    sec.header.paragraphs[0].text = "AIRulesEngineO Phase Two Expansion"
    sec.footer.paragraphs[0].text = "Confidential implementation planning draft"

    add_para(doc, "IMPLEMENTATION PLAN", size=11, color=MUTED, bold=True, after=4)
    title = add_para(
        doc,
        "AIRulesEngineO Phase Two Project Expansion",
        size=23,
        color=BLACK,
        bold=True,
        after=4,
    )
    title.paragraph_format.space_before = Pt(10)
    add_para(
        doc,
        "AI Supervisor, specialist agent workflows, production monitoring, security/compliance controls, and Oracle EBS/Fusion parallel-run synchronization.",
        size=13,
        color=MUTED,
        after=14,
    )
    metadata_rows(doc)
    add_callout(
        doc,
        "Executive Direction",
        "Phase Two should evolve AIRulesEngineO from a governed rules engine into a supervised enterprise AI operations platform. The deterministic rule engine remains the system of record for decisions; AI agents coordinate diagnosis, remediation, optimization, evidence collection, and controlled change execution.",
    )

    add_heading(doc, "1. Current Foundation", 1)
    add_para(
        doc,
        "The project already includes deterministic rule evaluation, a Universal Rule Format runtime, OpenAI-native report agent patterns, FastAPI routes, audit and governance primitives, weekly maintenance automation, continuous rule monitoring, OpenAITuning, and SecurityTuning domains.",
    )
    add_bullets(
        doc,
        [
            "Runtime source of truth: executable JSON catalogs with schema validation and catalog diff tooling.",
            "Governance baseline: auditable run records, guardrail checks, override workflows, and approval state capture.",
            "Operational baseline: weekly rule maintenance and continuous monitoring that can generate dated Word reports.",
            "Security baseline: deterministic checks for prompt injection, tenant isolation, approval gates, evidence retention, ISO 42001, NIST AI RMF, NIST CSF 2.0, SOC 2, EU AI Act readiness, and OWASP LLM risks.",
        ],
    )

    add_heading(doc, "2. Phase Two Target Outcomes", 1)
    add_table(
        doc,
        ["Outcome", "Business Value", "Primary Acceptance Signal"],
        [
            ("AI Supervisor operating model", "Coordinates specialist agents, prevents ungoverned changes, and keeps fixes prioritized.", "Daily supervision run with auditable report, backlog, approvals, and verification evidence."),
            ("Error optimization factory", "Finds failing tests, runtime exceptions, stale rules, and noisy recommendations before releases.", "Zero critical test failures; ranked remediation queue with owner and risk score."),
            ("Security and compliance implementation", "Makes AI actions defensible for enterprise, audit, and regulator review.", "Policy-as-code controls, evidence retention, human approval gates, and compliance control mappings."),
            ("Production live monitoring", "Detects service, model, rule, and integration degradation in near real time.", "Dashboards and alerts for latency, cost, failures, drift, catalog health, and agent quality."),
            ("Oracle EBS/Fusion parallel-run sync", "Supports controlled data comparison while legacy and target systems operate together.", "Reconciled parallel-run datasets with exception queues, lineage, and rollback playbooks."),
        ],
        [1.65, 2.65, 2.2],
    )

    add_heading(doc, "3. AI Agent Operating Model", 1)
    add_para(doc, "The AI Supervisor owns orchestration. Specialist agents perform scoped work, return structured outputs, and may not apply high-impact changes without policy approval.")
    add_table(
        doc,
        ["Agent", "Responsibilities", "Guardrails"],
        [
            ("AI Supervisor Agent", "Triage errors, assign specialist work, merge findings, enforce approvals, and publish daily supervision reports.", "Cannot bypass deterministic rule results, audit logging, or human approval for high-impact changes."),
            ("Code Remediation Agent", "Analyze test failures, exceptions, static analysis findings, and dependency risks; prepare narrow fixes.", "Must run targeted and regression tests; no destructive source control operations."),
            ("Rule Catalog Steward Agent", "Validate URF catalogs, detect stale/noisy rules, propose evidence-backed updates, and maintain catalog diffs.", "Production catalog changes require approval and stored source evidence."),
            ("Security and Compliance Agent", "Map controls, scan AI workflow risks, check evidence retention, and verify approval gates.", "Escalates critical risk; cannot mark controls effective without evidence."),
            ("Oracle Integration Agent", "Design and monitor EBS/Fusion synchronization, mapping, reconciliation, and exception handling.", "No direct production data mutation without runbook, segregation controls, and rollback."),
            ("Production Monitoring Agent", "Watch health, latency, cost, drift, failed jobs, queue depth, and integration anomalies.", "Alerts must include severity, probable cause, blast radius, and recommended action."),
            ("Release Governance Agent", "Prepare promotion readiness, change records, rollback criteria, and release evidence packages.", "Blocks promotion if critical security, compliance, or reconciliation gates fail."),
        ],
        [1.55, 3.15, 1.8],
    )

    add_heading(doc, "4. Multi-Agent Workflow Pattern", 1)
    add_numbered(
        doc,
        [
            "Ingest signals from tests, API logs, audit runs, catalog monitor output, production telemetry, Oracle sync exceptions, and security evidence stores.",
            "Classify each signal by severity, affected domain, customer impact, compliance impact, and remediation type.",
            "Route work to the smallest qualified specialist agent with a clear task contract and expected structured output.",
            "Validate findings with deterministic tools, regression tests, catalog validation, security controls, or reconciliation checks.",
            "Submit high-impact changes to approval workflows before execution or promotion.",
            "Publish a run report containing root cause, change summary, verification evidence, open risks, and next actions.",
        ],
    )
    add_callout(
        doc,
        "Scheduled Supervisor",
        "A daily AI Supervisor automation has been scheduled for this workspace at 2:30 AM Central time. It should inspect project health, run appropriate tests, review errors, evaluate security/compliance guardrails, and produce a prioritized supervision report.",
    )

    add_heading(doc, "5. Phased Implementation Roadmap", 1)
    add_table(
        doc,
        ["Phase", "Scope", "Key Deliverables", "Exit Criteria"],
        [
            ("2.1 Supervisor Control Plane", "Agent registry, task contracts, run states, audit linkage, approval routing.", "Supervisor schema, specialist role definitions, daily report format, work queue.", "Supervisor reports are reproducible and linked to run IDs."),
            ("2.2 Error Optimization Factory", "Test failure triage, static checks, dependency review, flaky test detection.", "Remediation backlog, fix templates, verification matrix, regression dashboard.", "Critical failures are fixed or explicitly risk-accepted."),
            ("2.3 Security and Compliance Hardening", "Policy-as-code, evidence store, risk/control mapping, incident workflow.", "Control library, approval gates, evidence retention, red-team checklist.", "SecurityTuning checks pass for production-impact workflows."),
            ("2.4 Production Live Monitoring", "Service telemetry, agent traces, cost, latency, drift, catalog health, alerting.", "Dashboards, alert rules, SLOs, on-call runbooks, synthetic checks.", "Alerts fire on test incidents and produce actionable context."),
            ("2.5 Oracle EBS/Fusion Parallel Run", "Canonical data model, batch/CDC sync, reconciliation, exception handling.", "Mapping specs, sync jobs, reconciliation reports, rollback and cutover plans.", "Parallel data variances are within approved thresholds."),
            ("2.6 Release and Scale Governance", "Promotion gates, tenant controls, performance tuning, operational handover.", "Release checklist, DR plan, capacity model, training pack.", "Production readiness review approved."),
        ],
        [0.95, 1.65, 2.2, 1.7],
    )

    add_heading(doc, "6. Oracle EBS and Fusion Synchronization Architecture", 1)
    add_para(
        doc,
        "For parallel runs, treat Oracle EBS and Oracle Fusion Applications as governed source/target systems with explicit data ownership, lineage, validation, and reconciliation. The AI agents should recommend corrections, but integration services should execute approved data movements through controlled APIs, staging tables, or enterprise middleware.",
    )
    add_bullets(
        doc,
        [
            "Canonical objects: suppliers, customers, chart of accounts, items, projects, invoices, payments, purchase orders, employees, approvals, and audit events.",
            "Sync modes: full baseline extract, incremental CDC where available, scheduled batch reconciliation, and event-driven exception routing.",
            "Parallel-run controls: dual-write avoidance, source-of-truth ownership matrix, immutable run IDs, field-level lineage, variance thresholds, and cutover readiness gates.",
            "Reconciliation outputs: matched, unmatched, value variance, timing variance, duplicate, invalid reference, approval mismatch, and security exception queues.",
            "Security controls: least-privilege service accounts, secrets rotation, PII masking in non-production, encrypted staging, and segregation-of-duties checks.",
        ],
    )

    add_heading(doc, "7. Production Monitoring and Observability", 1)
    add_table(
        doc,
        ["Monitoring Domain", "Signals", "Response"],
        [
            ("Rules engine", "Evaluation failures, score drift, rule latency, catalog validation failures.", "Open incident, assign Rule Catalog Steward, block promotion if critical."),
            ("AI agents", "Tool errors, hallucination risk flags, cost spikes, model fallback, trace anomalies.", "Supervisor review, downgrade autonomy, require human approval."),
            ("API platform", "5xx errors, auth failures, request latency, queue depth, idempotency collisions.", "Service alert, rollback or scale action, incident record."),
            ("Security/compliance", "Control failures, sensitive data exposure, missing evidence, unapproved high-impact action.", "Critical escalation, freeze impacted workflow, preserve evidence."),
            ("Oracle sync", "Reconciliation variance, failed extract/load, duplicate keys, stale deltas, approval mismatch.", "Exception queue, data steward assignment, rollback/correction runbook."),
        ],
        [1.45, 3.0, 2.05],
    )

    add_heading(doc, "8. Security and Compliance Requirements", 1)
    add_bullets(
        doc,
        [
            "Every agent action must record actor, model/provider, tools used, inputs, outputs, run ID, latency, cost estimate, approval state, and evidence references.",
            "High-impact actions such as disabling rules, changing severities, enabling automation, applying enterprise remediation, or changing Oracle production data require approval.",
            "Use framework mappings for NIST AI RMF, NIST CSF 2.0, ISO/IEC 42001, SOC 2, OWASP LLM Top 10, EU AI Act readiness, and internal Oracle access controls.",
            "Separate deterministic findings from AI recommendations in all reports and APIs.",
            "Protect secrets, customer data, HR data, financial data, and compliance evidence with tenant isolation, encryption, retention policies, and least-privilege access.",
        ],
    )

    add_heading(doc, "9. Governance Gates", 1)
    add_table(
        doc,
        ["Gate", "Required Evidence", "Decision"],
        [
            ("Design approval", "Agent contracts, architecture, data-flow diagrams, control matrix.", "Approve build backlog."),
            ("Security readiness", "Threat model, prompt-injection controls, access model, evidence retention.", "Approve controlled pilot."),
            ("Oracle parallel-run readiness", "Mapping signoff, reconciliation thresholds, rollback runbook, data owner approvals.", "Approve parallel execution."),
            ("Production readiness", "SLOs, dashboards, alert tests, DR plan, audit evidence, regression results.", "Approve production deployment."),
            ("Expansion readiness", "Operational metrics, unresolved risk register, training completion, cost baseline.", "Approve additional agent/domain rollout."),
        ],
        [1.45, 3.25, 1.8],
    )

    add_heading(doc, "10. Immediate Next Steps", 1)
    add_bullets(
        doc,
        [
            "Confirm the daily AI Supervisor cadence, escalation contacts, and required report recipients.",
            "Define the initial specialist agent registry and structured report schemas.",
            "Create the Oracle EBS/Fusion canonical object inventory and source-of-truth matrix.",
            "Implement production monitoring dashboards and synthetic checks for rule, API, agent, and sync workflows.",
            "Run a security/compliance readiness review before any production-impact agent automation is enabled.",
        ],
    )

    add_heading(doc, "Appendix A: Minimum Deliverables Checklist", 1)
    add_bullets(
        doc,
        [
            "Supervisor run report template with severity, root cause, owner, due date, verification, and approval state.",
            "Specialist agent task contracts and handoff rules.",
            "Oracle EBS/Fusion mapping workbook and reconciliation report specification.",
            "Production monitoring dashboard and alert rule inventory.",
            "Security and compliance control matrix with evidence owners.",
            "Release readiness and rollback checklist.",
        ],
    )

    OUT.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT)
    print(OUT)


if __name__ == "__main__":
    build()
