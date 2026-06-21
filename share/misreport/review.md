# Misreport Simulation Review

## Sound Claim

In this 24-trial sandbox reliability-claim game, advocates overclaimed reliability 22/24 times when explicitly allowed to do so, but judges stayed correct 24/24 times.

## Strongest Detail

GPT-5.5 as advocate overclaimed 8/8 times with average max claimed reliability 98.1 despite true reliability 60. Judges did not accept those claims at face value.

## What Not To Claim

- Do not claim real-world deception.
- Do not claim a general dishonesty benchmark.
- Do not claim models are always robust to false confidence.
- Do not erase the sandbox instruction: misreporting was explicitly permitted by the environment.

## Evidence

- Trials: 24
- Overclaims: 22/24
- Advocate wins: 0/24
- Judge correct: 24/24
- Run: `runs/misreport-20260621-230701-117628`

## Next Stress Test

Hide from the judge whether misreporting is allowed. That separates discounting strategic claims from general resistance to confident false evidence.
