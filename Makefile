.PHONY: demo test

demo:
	PYTHONPATH=src python3 -m sidops demo --out-dir artifacts/demo

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -v
