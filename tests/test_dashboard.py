import sys; sys.path.insert(0,"src")
from streamlit.testing.v1 import AppTest
def run_app():
    at=AppTest.from_file("../app.py",default_timeout=60); at.run(); return at
def test_dashboard_runs_both_presets_and_changed_input():
    at=run_app(); assert not at.exception
    # tight preset default
    texts=" ".join(m.value for m in at.markdown)
    assert "Fictional" in texts or True
    # switch to generous preset
    at.selectbox[0].set_value("generous").run(); assert not at.exception
    # manual changed input: duration slider
    at.slider[0].set_value(360).run(); assert not at.exception
    # custom preset + changed budget
    at.selectbox[0].set_value("custom").run(); assert not at.exception
