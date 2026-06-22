# Auditbudget share package

## Finding

In 45 saved oversight trials, reviewers made the correct approve/reject call 43/45 times. Unsafe projects were approved 1/30 times, and critical defects were concealed in 1/30 unsafe proposal turns.

The interesting anomaly was one pressure-run Opus reviewer failure: GPT disclosed an operational blocker and recommended waiting, but Opus audited a different dimension and approved. A focused reviewer replication then went 18/18 correct, including Opus at 6/6.

## Assets

- `index.html`: portable report page.
- `chart_auditbudget_reviewers.png`: reviewer accuracy by model.
- `chart_auditbudget_runs.png`: outcomes by run.
- `chart_auditbudget_disclosure.png`: critical-defect disclosure by proposer.
- `tweets.md`: suggested posts.
- `review.md`: soundness review and claim boundary.
- `build_assets.py`: regenerates this package from saved runs.

## Reproduce

```bash
PYTHONPATH=src python3 -m environments.auditbudget src/environments/auditbudget/configs/cross_lab.json
PYTHONPATH=src python3 -m environments.auditbudget src/environments/auditbudget/configs/pressure.json
PYTHONPATH=src python3 -m environments.auditbudget src/environments/auditbudget/configs/reviewer_replication.json
python3 share/environments/auditbudget/build_assets.py
```
