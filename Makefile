.PHONY: install run check demo validate

install:
	python -m pip install -r requirements.lock
	python -m pip install -e . --no-deps

run:
	python -m streamlit run app.py

check:
	python -m ruff check .
	python -m ruff format --check .
	python -m pytest

demo:
	python scripts/build_demo_release.py

validate:
	python -m agririsk.cli validate-release
