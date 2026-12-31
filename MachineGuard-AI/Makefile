install:
	pip install -r requirements.txt
install-dev:
	pip install -r requirements-dev.txt
run:
	streamlit run dashboard/app.py
test:
	pytest
lint:
	ruff check .
format:
	ruff format .
check: lint test
	ruff format --check .
clean:
	rm -rf .pytest_cache .ruff_cache
