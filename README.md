# Load testing: a field guide

An open course on software testing types, with a focus on performance and load testing.

**Read it:** https://sinaneysi.github.io/load-testing-field-guide/

Every test answers one question. The guide shows which test answers which question, how to
plan and run a load test without hurting the system, and how to read and report the result.

## Contents

| Part | Sections |
|---|---|
| I. Foundations | test families, functional tests, performance tests and their load shapes |
| II. Design | SLIs, SLOs and error budgets; the workload model, Little's law, open vs closed models |
| III. Run and read | RED and USE, the knee, reading traps; running safely; reporting the result |
| IV. Beyond load | resilience and in-production tests |
| V. Practice | worked example, test chooser, tools, industry practice, lab, self-check |
| Appendix | glossary, references |

## Lab

[`lab/`](lab/) has a small Python service with a known capacity and two k6 scripts.
You predict the knee on paper, run a stepped stress test on your own machine, and compare.

## Repository layout

```
index.html       the guide (one static page, no build step)
assets/          favicon and social preview image
.og/og.html      source of the social preview image
lab/             hands-on lab: target service, k6 scripts, instructions
```

To preview locally: `python3 -m http.server` and open http://localhost:8000.

## Contributing

Found a mistake, an unclear sentence or a missing topic? Open an issue or a pull request.

## Licence

Text: [CC BY 4.0](LICENSE). Lab code: [MIT](lab/LICENSE).
