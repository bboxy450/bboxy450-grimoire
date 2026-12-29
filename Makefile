# bboxy450-workbooks · Please retain credit when reusing this source.
# https://github.com/bboxy450/bboxy450-workbooks/blob/main/ATTRIBUTION.md
.PHONY: test
test:
	python3 -m unittest discover -v

.PHONY: test-cad
test-cad:
	python3 test_cad_parity.py
