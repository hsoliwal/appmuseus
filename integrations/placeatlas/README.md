# PlaceAtlas text-only interchange extension (review candidate)

A standalone, dependency-free Python 3 projection for an **explicitly curated synthetic** translation file. It is not a Laravel plugin, database exporter, route, deployment, or publisher. Based on the reviewed PecaTraduccio model's idioma/titol/descripcio field names. `id` is a separately assigned opaque fixture ID, not a donor database identifier. Only the four named fields are allowed; a single locale is supplied explicitly; duplicates and unexpected fields fail. The canonical output has id/title/description only and is still a draft requiring independent review.

Run `python3 test_project_text.py` and `python3 project_text.py en fixture.json new-output.json` in this directory. The output must not already exist. Never export actual app records or assets in this fixture. Original donor license stays with the upstream project; extension is an original source candidate, not copied donor implementation.
