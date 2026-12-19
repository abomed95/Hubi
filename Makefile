PY ?= python3

.PHONY: install demo chat test eval corpus train dashboard seed-radar telegram whatsapp pdfs clean

install:
	$(PY) -m pip install -r requirements.txt

demo:            ## simulateur de chat hors ligne (Streamlit)
	$(PY) -m hubi demo

chat:            ## chat dans le terminal
	$(PY) -m hubi chat --record

test:
	$(PY) -m pytest -q

eval:            ## metrics.json + docs/results.md
	$(PY) -m hubi eval

corpus:
	$(PY) -m hubi corpus

train:
	$(PY) -m hubi train

dashboard:       ## radar ANC (données de démo SYNTHÉTIQUES si base vide)
	$(PY) -m hubi dashboard

seed-radar:
	$(PY) -m hubi seed-radar --reset

telegram:        ## nécessite TELEGRAM_BOT_TOKEN
	$(PY) -m hubi telegram

whatsapp:        ## squelette, non testé en réel
	$(PY) -m hubi whatsapp

pdfs:
	bash scripts/build_pdfs.sh

clean:
	rm -f models/*.joblib data/radar.sqlite
