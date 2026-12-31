from streamlit.testing.v1 import AppTest


def test_dashboard_runs_in_simulation():
    app = AppTest.from_file("../dashboard/app.py", default_timeout=30).run()
    assert not app.exception
    assert any("SIMULATION" in w.value for w in app.warning)
