from pathlib import Path

from scripts.run_evaluation import non_overwriting_output_path


def test_keeps_requested_path_when_it_does_not_exist(tmp_path):
    requested = tmp_path / "evaluation-results.json"

    assert non_overwriting_output_path(requested) == requested


def test_uses_next_available_version_without_overwriting(tmp_path):
    requested = tmp_path / "evaluation-results.json"
    requested.write_text("first run", encoding="utf-8")
    (tmp_path / "evaluation-results-2.json").write_text("second run", encoding="utf-8")

    result = non_overwriting_output_path(requested)

    assert result == tmp_path / "evaluation-results-3.json"
    assert requested.read_text(encoding="utf-8") == "first run"
    assert (tmp_path / "evaluation-results-2.json").read_text(encoding="utf-8") == "second run"
