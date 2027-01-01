from streamlit.testing.v1 import AppTest


def test_dashboard_runs_in_simulation():
    app = AppTest.from_file("../dashboard/app.py", default_timeout=30).run()
    assert not app.exception
    assert any("SIMULATION" in w.value for w in app.warning)


def test_dashboard_waits_for_csv():
    app = AppTest.from_file("../dashboard/app.py", default_timeout=30).run()
    app.radio[0].set_value("CSV upload").run()
    assert not app.exception
    assert any("Upload a recording" in i.value for i in app.info)
