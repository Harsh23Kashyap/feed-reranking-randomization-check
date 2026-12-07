# Paper selection

Checked 2026-12-02. Quick depth: candidates were taken in order and the first one passing the feasibility gate won. Four candidates were looked at; the first three failed.

Gate: CPU-only Apple laptop, free tools, public code with a license, public data, primary experiment plus its clean rerun under about 30 minutes, no new participants, no scraping, no paid API.

## Candidate 1: AI Simulations Grounded in Rich Self-Reports Increase Accuracy and Reduce Distortion

- Venue and year: arXiv 2411.10109 v4 (first posted 2024-11-15, updated 2026-11-16); earlier titled "Generative Agent Simulations of 1,000 People".
- Authors (arXiv listing): Joon Sung Park, Carolyn Q. Zou, Jonne Kamphorst, Niles Egan, Aaron Shaw, Benjamin Mako Hill, Carrie Cai, Meredith Ringel Morris, Percy Liang, Robb Willer, Michael S. Bernstein (last author). Affiliations not checked in the PDF because the paper failed the gate first.
- Open access: https://arxiv.org/abs/2411.10109
- Code: https://github.com/joonspk-research/genagents, MIT license (LICENSE file read, "Copyright (c) 2024 Joon Sung Park").
- Data: the 1,052 interview-based agents are not public. The repo README says they will be offered "via a restricted API for research purposes", with individual responses behind a review process.
- Gate: authorship pass; access pass; artifact pass; data FAIL (restricted); compute FAIL (the README requires "An OpenAI API key with access to GPT-4 or GPT-3.5-turbo models", a paid API, and hundreds of generations per participant do not fit a CPU budget).
- Substance scores: not scored (gate failed).

## Candidate 2: Jury Learning: Integrating Dissenting Voices into Machine Learning Models

- Venue and year: CHI 2022 (Best Paper per the homepage); arXiv 2202.02950 v1.
- Authors: Mitchell L. Gordon, Michelle S. Lam, Joon Sung Park, Kayur Patel, Jeffrey T. Hancock, Tatsunori Hashimoto, Michael S. Bernstein (last author).
- Open access: https://arxiv.org/abs/2202.02950
- Code: no repository URL appears in the arXiv source (searched the LaTeX for GitHub links; only template issue links found).
- Data: toxicity dataset provided by Deepak Kumar (acknowledgments); release terms not checked.
- Gate: authorship pass; access pass; artifact FAIL (no released code); compute not checked.
- Substance scores: not scored (gate failed).

## Candidate 3: Generative Agents: Interactive Simulacra of Human Behavior

- Venue and year: UIST 2023; arXiv 2304.03442.
- Authors: Joon Sung Park and others, Michael S. Bernstein last author (full list not re-checked).
- Code: https://github.com/joonspk-research/generative_agents, Apache License 2.0 (LICENSE file read).
- Data: the repo ships two base simulations and one 3-agent demo log (July1_the_ville_isabella_maria_klaus-step-3-20). The full two-day 25-agent run behind the paper's diffusion and evaluation results is not in the README's list of released storage.
- Gate: artifact pass; data FAIL for the primary results (no released 25-agent log); compute FAIL (a fresh run needs thousands of LLM calls through the OpenAI API).
- Substance scores: not scored (gate failed).

## Candidate 4: Reranking partisan animosity in algorithmic social media feeds alters affective polarization

- Venue and year: Science (2025), arXiv 2411.14652 v2.
- Authors and affiliations (from the arXiv LaTeX source): Tiziano Piccardi (Johns Hopkins University; work done while at Stanford), Martin Saveski (University of Washington), Chenyan Jia (Northeastern University), Jeffrey Hancock (Stanford), Jeanne Tsai (Stanford), Michael Bernstein (Stanford). Bernstein is last author; author contributions list him under conceptualization, methodology, writing, supervision, project administration and funding.
- Open access: https://arxiv.org/abs/2411.14652 (arXiv non-exclusive distribution license).
- Code and data: Dryad doi:10.5061/dryad.hmgqnk9tj, version 8, license CC0 1.0 (Dryad metadata). 27 files: 15 R scripts, 10 CSV files, README.md, requirements.md, all small (largest is emotions_infeed.csv at 1,457,437 bytes). All 27 files downloaded and match Dryad's sha256 digests (27 of 27).
- Data content: de-identified survey and in-feed responses with anonymized participant IDs; age is removed from the public release ("Excluded in public release due to the Dryad's requirements"). The primary analysis does not use age.
- Gate:
  - Authorship: pass (Stanford, last author).
  - Access: pass (arXiv full text and LaTeX source).
  - Artifact: pass with a note. The released analysis code is R (lme4, lmerTest, broom), and R is not installed here. The primary models are one OLS regression and one random-intercept linear mixed model per arm, which a short Python script with pip packages (pandas, statsmodels) can refit; the R scripts serve as the reference. A free R install is an optional cross-check.
  - Data: pass (CC0, public). Scripted downloads from Dryad return HTTP 401 or 403 (API token or bot check), so the files were fetched through a local browser session; a fresh machine needs the same browser step.
  - Compute fit: pass. Two OLS fits on 622 and 468 participants and two mixed models on 6,116 and 4,778 in-feed responses take seconds on a CPU.
  - Scale: full scale; nothing is shrunk.
  - Ethics: released de-identified data only, no new participants, no scraping, no re-identification. Ethics check: the paper reports IRB approval and informed consent (SI "Ethical Considerations"); the reproduction only refits published models on the CC0 release.
- Pre-check run on the release: the intersection rule in 03_polarizaton_main.R gives 622 Reduced and 468 Increased participants and 6,116 and 4,778 in-feed responses, matching Tables S19 and S20 (authored diagnostic, counts only, no model fitted yet).
- Substance scores:
  - Scientific value 26 of 30: preregistered field experiment, N = 1,256, causal estimate of feed ranking on affective polarization.
  - Centrality 20 of 25: the primary outcome of the paper; Bernstein is last author and supervisor, but first authors did the analysis.
  - Headroom 15 of 20: effects are near the significance edge (post-experiment P = 0.035 and 0.036), so checks on inference choices such as robust standard errors, randomization inference or the baseline imputation rule have real room.
  - Scale invariance 15 of 15: the full released data are used.
  - Application and fit 8 of 10: social computing and algorithmic feeds match his group's stated focus.
  - Total 84 of 100.

## Chosen paper

Chosen paper: Candidate 4, "Reranking partisan animosity in algorithmic social media feeds alters affective polarization" (Piccardi, Saveski, Jia, Hancock, Tsai, Bernstein; Science 2025; arXiv 2411.14652 v2).

Why it won: it is the only one of the 4 candidates that passed the gate. The data and code are public under CC0, the primary result (Figure 2, Tables S19 and S20) is four regression coefficients that refit in seconds on a CPU, and no LLM generation or new participants are needed. Candidates 1 to 3 failed on restricted data, missing code, or paid-API generation.
