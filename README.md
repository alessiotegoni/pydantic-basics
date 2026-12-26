# Pydantic Basics

Appunti ed esempi commentati su **Pydantic**, la libreria Python che valida i dati a partire dai type hint. Il codice segue il tutorial di Corey Schafer.

Tutto sta in `main.py`: modelli con vincoli sui campi, valori predefiniti, validazione, modelli annidati e conversione da e verso dizionari e JSON.

## Avvio

Serve [uv](https://docs.astral.sh/uv/).

```bash
uv run main.py
```

Due righe (`user.bio = 123` e `user.email = ...`) provano a modificare un modello `frozen`: Pydantic le rifiuta con un `ValidationError` e lo script si ferma. Per eseguire anche gli esempi successivi, commentale.
