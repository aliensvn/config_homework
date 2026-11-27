PYTHON ?= python3
export PYTHONPATH := src

.PHONY: install test run examples

install:
	$(PYTHON) -m pip install -r requirements.txt

test:
	$(PYTHON) -m unittest discover -s tests -v

run:
	$(PYTHON) -m confconv -o out.yaml

examples:
	$(PYTHON) -m confconv -o examples/game.yaml < examples/game.conf
	$(PYTHON) -m confconv -o examples/server.yaml < examples/server.conf
