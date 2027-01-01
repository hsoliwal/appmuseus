# PlaceAtlas text-only interchange extension (review candidate)

A standalone, dependency-free Python 3 projection for an **explicitly curated synthetic** translation file. It is not a Laravel plugin, database exporter, route, deployment, or publisher. Based on the reviewed PecaTraduccio model's idioma/titol/descripcio field names. `id` is a separately assigned opaque fixture ID, not a donor database identifier. Only the four named fields are allowed; a single locale is supplied explicitly; duplicates and unexpected fields fail. The canonical output has id/title/description only and is still a draft requiring independent review.

Run `python3 test_project_text.py` and `python3 project_text.py en fixture.json new-output.json` in this directory. The output must not already exist. Never export actual app records or assets in this fixture. Original donor license stays with the upstream project; extension is an original source candidate, not copied donor implementation.

## Interrupted exports

A failed write could leave a prefix of the JSON at the requested name. The next attempt then refused to overwrite it. The CLI now closes a staged file in a temporary directory beside the destination. It creates the destination with one exclusive hard link. An existing destination wins even when another process creates it during export.

Use a trusted local directory that supports hard links. Validation, write, close or link failure returns REJECTED without publishing a partial candidate. A retry needs a free output name. If cleanup fails, CLEANUP_REQUIRED reports a possible leftover staging directory. A committed output remains valid. Abrupt process termination can leave staging files. Power-loss durability and network file systems are outside this guarantee.

Run `python3 -B test_project_text.py` for the competing-writer and retry checks. The file-size limit test runs on Linux. The projection, language set and review policy are unchanged.

Reference for exclusive publication — [python-atomicwrites, MIT](https://github.com/untitaker/python-atomicwrites/blob/4183999d9b7e81af85dee070d5311299bdf5164c/atomicwrites/__init__.py). This implementation uses only the standard library.
