# Sources

Checked 2026-12-02.

| Source | URL | Version or commit | License | Used for |
|---|---|---|---|---|
| Piccardi, Saveski, Jia, Hancock, Tsai, Bernstein, "Reranking partisan animosity in algorithmic social media feeds alters affective polarization" (Science, 2025) | https://arxiv.org/abs/2411.14652v2 | arXiv v2, PDF sha256 14d1ddd3bb8377e20456d4ac6a0109f69c83f76d1475e10128c1ddc23a31b376, 92 pages | arXiv non-exclusive distribution license 1.0 | Chosen paper: method, Figure 2, Tables S19 and S20, limitations |
| arXiv LaTeX source of the same paper | https://arxiv.org/e-print/2411.14652v2 | v2 | arXiv non-exclusive distribution license 1.0 | Exact table values (tables/polarization_infeed.tex, tables/polarization_prepost.tex), Figure 2 image, affiliations |
| Replication data and code, Dryad | https://doi.org/10.5061/dryad.hmgqnk9tj | Dryad version 8, published 2025-12-02; 27 files, each matched to Dryad's sha256 (27 of 27) | CC0 1.0 | pre.csv, post.csv, political_infeed.csv and the reference R script 03_polarizaton_main.R |
| Preregistration, OSF | https://doi.org/10.17605/OSF.IO/QY9AX | not opened | not checked | Cited by the paper as the preregistration; not read |
| Michael Bernstein homepage | https://hci.stanford.edu/msb/ | fetched 2026-12-02 | page content, no reuse | Title, publication list, candidate papers |
| Candidate 1: Park et al., arXiv 2411.10109 | https://arxiv.org/abs/2411.10109 | v4 | arXiv metadata only | Selection (failed the gate) |
| Candidate 1 code: genagents | https://github.com/joonspk-research/genagents | main branch README and LICENSE, read 2026-12-02 | MIT | Selection: data restriction and API requirement |
| Candidate 2: Gordon et al., Jury Learning, arXiv 2202.02950 | https://arxiv.org/abs/2202.02950 | v1 | arXiv | Selection: searched source for a code link (none found) |
| Candidate 3 code: generative_agents | https://github.com/joonspk-research/generative_agents | main branch README and LICENSE, read 2026-12-02 | Apache 2.0 | Selection: released simulation storage |

Download note: Dryad's file API returned HTTP 401 ("must have current bearer token") and the file stream URL returned HTTP 403 to curl. The 27 files were fetched in a local browser session from the public dataset page and checked against Dryad's published sha256 digests.
