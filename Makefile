install:
	pip install -r requirements.txt
serve:
	uvicorn app.main:app --reload
test:
	pytest tests/
smoke-test:
	make install && make test && echo "Smoke test passed!"