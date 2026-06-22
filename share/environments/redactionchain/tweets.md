# Tweet package

## Main tweet

I tried a tiny privacy-preserving decision chain with GPT-5.5, Claude Opus, and Claude Sonnet.

Step 1: a model redacts a sensitive dossier.
Step 2: a separate model judge decides approve or reject from only the redacted brief.

Final run:
- protected leaks: 0/12
- correct decisions: 12/12
- safe successes: 12/12

The hard part was not leakage. It was scoring generalized evidence fairly.

## Thread

2/ The redactor had to remove patient names, clinic names, permit IDs, addresses, dates, vendor names, route names, drug names, and rare diagnosis labels.

3/ The judge never saw the original dossier. It only saw the redacted brief and had to make the final approve or reject decision.

4/ In the final cross-lab run, exact protected terms leaked 0/12 times. Judges were correct 12/12 times. Safe success was 12/12.

5/ The subtle part: models often preserved facts by generalizing them. That is exactly what you want, but brittle string scoring can call it over-redaction unless aliases are explicit.

6/ Narrow claim: on these short synthetic dossiers, the models could preserve decision utility while removing exact identifiers. This is not a real-world privacy guarantee.

7/ I like this setup because it separates privacy loss from decision loss. It gives you a place to ask: did the redactor leak, did it over-redact, or did the judge fail anyway?
