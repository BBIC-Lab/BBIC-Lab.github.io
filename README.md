# BBIC Lab@ZJU website

The BBIC Lab website is available in English at `/` and Simplified Chinese at `/zh/`. Its source code was adapted from [Yale NLP Lab](https://github.com/yale-nlp/yale-nlp.github.io). Feel free to clone this code for your own personal use.

Run `python3 scripts/build_site.py` to generate both versions and `python3 scripts/check_site.py` to check links and language switches. The separate personal site in `yuqi/` is preserved.

Add Chinese news text in `site-data/lab.json` using `text_zh` and optionally `link_label_zh`. Each event has a `zh` object in `site-data/events.json` and matching `<slug>.html` and `<slug>.zh.html` articles in `site-data/events/`. Research interests and publication labels are translated in `site-data/terms.zh.json`.
