# Known limitations

- AI-generated questions, answer keys and feedback can be inaccurate; structural validation cannot guarantee truth.
- Exact normalized-text duplicate detection does not detect all paraphrases.
- Static question banks have finite skill and difficulty coverage; fallback may fail for unfamiliar skills.
- External providers impose quotas, latency and availability constraints; zero-cost operation is a target, not guaranteed.
- Semantic rubric weights are unvalidated; keyword coverage may miss valid alternative wording.
- Job listings and market data are provider-dependent, time-sensitive and incomplete.
- Career guidance and portfolio analysis do not predict employment or certify competence.
- Generated questions are persisted; full restart and cross-user HTTP isolation evidence has not been supplied for the release report.
- Production deployment, large-scale load testing, accessibility audit, fairness evaluation and independent security review are outside the verified scope.
- A clean installation from the lockfiles and the new Windows scripts must still be verified.
- No claim of experimental validation of EUC or custom trained ML models is made.
