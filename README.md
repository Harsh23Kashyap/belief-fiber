# Belief Fiber

An independent interactive research companion to Rodriguez, Zhang, Erk and Durrett, *Improving LLMs via Validator-to-Generator Alignment* (EMNLP 2026). Explore how different compatible latent validity beliefs can preserve both generator distributions exactly. This companion studies authored finite agents, not model scores.

Website: https://harsh23kashyap.github.io/belief-fiber/

Start with case 64. Move from 25% to 75% between the endpoint laws: the A−B validator ordering reverses while all six G/H observables remain exact. Inspect sharp bounds, state masses and the residual identity; export the current law or certificate. The census shows all 189 configurations, including the adjusted score's zero strict reversals against original agents.

## Reproduce

Python standard library only. Run `python3 code/check.py` to independently validate saved results and reject four corruptions. Run `python3 code/run.py` to regenerate the sealed finite study. Read `study/PROTOCOL.md` and `study/seal.json` before interpreting the results. The runner uses support-basis enumeration; the checker uses affine nullspaces and coordinate facets. No model, GPU, corpus or upstream program is required.

`FINDINGS.md` states the numerical results and boundaries. `QUALITY.md` scopes interface checks and outstanding manual checks. `SOURCES.md` records the paper and pinned repository availability. `src/app.js` contains the browser's exact rational helper; `python3 build.py` regenerates the hashed script and data copy. Original code and authored cases are MIT licensed. No author or university affiliation or endorsement is implied.
