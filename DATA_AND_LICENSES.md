# Data and licenses

## Data used

- Piccardi et al. replication package, Dryad doi:10.5061/dryad.hmgqnk9tj (version 8), CC0. 27 files: CSV data and R scripts. The 4 CSVs the code reads (post.csv, pre.csv, political_infeed.csv, daily_stats.csv) are checked by sha256 against FEASIBILITY.md.
- The files are not redistributed in the public release. Download them from Dryad through a web browser (scripted downloads returned 401 or 403).
- The data are survey responses and feed aggregates released by the authors. This project collected no new data.

## Paper

Piccardi et al., "Reranking partisan animosity in algorithmic social media feeds alters affective polarization", Science 2025, arXiv 2411.14652v2. The PDF is not redistributed.

## Our code and text

MIT (LICENSE). Python dependencies (numpy, pandas, scipy, statsmodels, pytest) are BSD-style or MIT licensed and pinned in environment/uv.lock; the site's build tools (vite, typescript) are MIT and Apache-2.0 and are not shipped in website/dist/.
