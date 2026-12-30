# bboxy450-grimoire · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-grimoire/blob/main/ATTRIBUTION.md
.PHONY: test
test:
	python3 -m unittest discover -s tests -v

.PHONY: test-cad
test-cad:
	PYTHONPATH=. python3 tests/test_cad_parity.py
