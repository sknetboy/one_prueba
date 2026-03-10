PYTHON=python3

.PHONY: install ingest preprocess model alerts pipeline dashboard report clean

install:
	$(PYTHON) -m pip install -r requirements.txt

ingest:
	$(PYTHON) -m src.ingestion

preprocess:
	$(PYTHON) -m src.preprocessing

model:
	$(PYTHON) -m src.modeling

alerts:
	$(PYTHON) -m src.visualization

pipeline: ingest preprocess model alerts

dashboard:
	streamlit run app/dashboard.py

report:
	$(PYTHON) scripts/generate_report.py

clean:
	rm -f data/processed/*.csv
