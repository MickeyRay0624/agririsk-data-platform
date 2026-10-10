import pytest
from streamlit.testing.v1 import AppTest

from agririsk.config import ROOT


@pytest.mark.parametrize(
    "page,title",
    [
        (None, "Region overview"),
        ("agririsk/views/province.py", "Province evidence"),
        ("agririsk/views/intake.py", "Intake and review"),
    ],
)
def test_each_page_runs_and_labels_synthetic_data(monkeypatch, tmp_path, page, title):
    monkeypatch.setenv("APP_PROFILE", "local_operator")
    monkeypatch.setenv("SQLITE_PATH", str(tmp_path / "ui.sqlite"))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
    if page:
        app.switch_page(page).run()
    assert not app.exception
    assert app.title[0].value == title
    assert "SYNTHETIC DEMONSTRATION DATA" in app.warning[0].value


def test_public_intake_has_no_mutating_form(monkeypatch, tmp_path):
    database = tmp_path / "viewer.sqlite"
    monkeypatch.setenv("APP_PROFILE", "public_viewer")
    monkeypatch.setenv("SQLITE_PATH", str(database))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
    app.switch_page("agririsk/views/intake.py").run()
    assert not app.exception
    assert not app.button
    assert not database.exists()


def test_filters_update_the_selected_evidence(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_PROFILE", "local_operator")
    monkeypatch.setenv("SQLITE_PATH", str(tmp_path / "filters.sqlite"))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
    app.switch_page("agririsk/views/province.py").run()
    app.sidebar.selectbox(key="year_filter").set_value(2015).run()
    assert not app.exception
    assert "2015" in app.subheader[0].value
    assert len(app.get("download_button")) == 3


def test_manual_review_form_saves_a_final_decision(monkeypatch, tmp_path):
    monkeypatch.setenv("APP_PROFILE", "local_operator")
    monkeypatch.setenv("SQLITE_PATH", str(tmp_path / "form.sqlite"))
    app = AppTest.from_file(str(ROOT / "app.py"), default_timeout=20).run()
    app.switch_page("agririsk/views/intake.py").run()
    app.text_input[0].set_value("test-reviewer")
    app.text_area[0].set_value("Verified synthetic amount, scale and national reporting scope")
    app.button[0].click().run()
    assert not app.exception
    assert any("Final decision: accept" in item.value for item in app.success)
