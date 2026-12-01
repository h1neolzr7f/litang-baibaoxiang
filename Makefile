.PHONY: test bench cli-help clean

test:
	pytest -q

bench:
	python3 tools/bench_core.py

cli-help:
	python3 -m app.cli --help

clean:
	rm -rf .pytest_cache __pycache__
