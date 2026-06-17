import subprocess
import sys

from docx import Document


def test_continuous_rules_monitor_script_writes_dated_docx(tmp_path):
    result = subprocess.run(
        [
            sys.executable,
            "scripts/continuous_rules_monitor.py",
            "--max-proposals",
            "2",
            "--output-dir",
            str(tmp_path),
        ],
        check=True,
        capture_output=True,
        text=True,
    )

    docx_files = list(tmp_path.glob("AIRulesEngineO-Rule-Monitor-*.docx"))
    assert len(docx_files) == 1
    assert "Word report:" in result.stdout

    document = Document(docx_files[0])
    assert document.paragraphs[0].text == "AIRulesEngineO Continuous Rule Monitor"
    assert len(document.tables) >= 3
