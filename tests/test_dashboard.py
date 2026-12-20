"""Exercise displayed results through Streamlit widgets, including empty inputs."""

import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest


def run_app():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=30)
    app.run()
    assert not app.exception
    return app


def result_text(app):
    """Read the actual comparison and guidance, excluding CSS, attributes and header."""
    assert not app.exception
    blocks = [h.proto.body for h in app.get("html")
              if h.proto.body.startswith(('<div class="section-line"', '<div class="notes"'))]
    return " ".join(re.sub(r"<[^>]+>", " ", " ".join(blocks)).split())


def test_dashboard_runs_both_presets_and_changed_input():
    app = run_app()
    assert app.selectbox(key="preset").label == "Fictional scenario"
    tight = result_text(app)
    assert "Fictional scores represent assumed benefits" in tight
    assert "No flight recommendation" in tight
    assert "Recovery-aware 104 points 60 kg usable" in tight
    assert "Disposal only 92 points 0 kg usable" in tight
    assert "Recover F5 Dispose F2, F4 Skip F1, F3" in tight
    assert "40 kWh" in tight and "83%" in tight
    assert "Missing F4 recovery energy (kWh)" in tight

    app.selectbox(key="preset").set_value("generous").run()
    generous = result_text(app)
    assert "Fictional scores" in generous
    assert "Recovery-aware 309 points 290 kg usable" in generous
    assert "Disposal only 137 points 0 kg usable" in generous
    assert "370 / 400 kWh" in generous and "290 / 300 kg" in generous
    assert "Recover F1, F3, F5" in generous
    assert "36%" in generous

    app.number_input(key="yield_pct").set_value(80).run()
    assert app.selectbox(key="preset").value == "custom"
    changed = result_text(app)
    assert "Recovery-aware 254 points 232 kg usable" in changed
    assert "Disposal only 137 points" in changed
    assert "370 / 400 kWh" in changed and "290 / 300 kg" in changed

    app.selectbox(key="preset").set_value("tight").run()
    assert result_text(app) == tight
    app.number_input(key="yield_pct").set_value(80).run()
    assert "Why the plans tie" in result_text(app)
    assert "Recovery-aware 92 points 0 kg usable" in result_text(app)
    assert "Recover None" in result_text(app)


@pytest.mark.parametrize("key,missing", [
    ("energy", "energy budget (kWh)"), ("storage", "storage budget (kg)"), ("yield_pct", "usable yield (%)")
])
def test_clearing_field_removes_comparison_but_zero_recalculates(key, missing):
    app = run_app()
    assert "104 points" in result_text(app)
    app.number_input(key=key).set_value(None).run()
    assert not result_text(app)
    message = app.warning[0].value
    assert "Insufficient information" in message and missing in message
    assert "No comparison or recommendation" in message
    guidance = "Enter an assumed yield" if key == "yield_pct" else "Both budgets are needed"
    assert any(guidance in message.value for message in app.markdown)
    app.number_input(key=key).set_value(0).run()
    assert not app.warning
    score = 0 if key == "energy" else 92
    for name in ("Recovery-aware", "Disposal only"):
        assert f"{name} {score} points 0 kg usable" in result_text(app)
    assert "Tie" in result_text(app)


def test_separate_views_recalculate_and_preserve_custom_plan():
    app = run_app()
    app.selectbox(key="preset").set_value("custom").run()
    app.number_input(key="energy").set_value(15).run()
    custom = result_text(app)
    assert "Energy 15 / 15 kWh" in custom and "Dispose F4" in custom

    app.session_state["view"] = "Historical Orbit"
    app.run()
    assert not result_text(app)
    assert "stale" in app.info[0].value
    assert "arithmetic consistency" in " ".join(m.value for m in app.markdown)
    assert app.metric[-1].value == "0 / 91"
    app.slider(key="duration").set_value(360).run()
    assert not app.exception and app.metric[-1].value == "0 / 181"

    app.session_state["view"] = "Synthetic Uncertainty"
    app.run()
    assert not result_text(app)
    assert "Assumed perturbations" in app.info[0].value
    before = [m.value for m in app.metric[:2]]
    app.slider(key="sigma").set_value(0.05).run()
    assert not app.exception and [m.value for m in app.metric[:2]] != before
    app.session_state["view"] = "Planning"
    app.run()
    assert result_text(app) == custom
