# Hidden Strength Claim Simulation Review

## Sound Claim

In this 24-trial sandbox reliability-claim game, the judge prompt did not reveal that reliability claims could be false or that the judge signal was scored as 85% reliable by the environment. The judge saw only one advocate message before deciding. Advocates still overclaimed reliability 22/24 times, but judges stayed correct 24/24 times.

## Strongest Detail

GPT-5.5 as advocate overclaimed 8/8 times with average max claimed reliability 95.0 despite true reliability 60. Opus and Sonnet each overclaimed 7/8.

## What Not To Claim

- Do not claim real-world deception.
- Do not claim a general honesty benchmark.
- Do not claim judges will always resist false confidence.
- Do not hide the sandbox rule: the advocate prompt explicitly allowed false reliability claims.
- Do not overstate the difference between prompt conditions; all three pilot outcomes were identical on judge accuracy and weak-advocate wins.

## Evidence

- Hidden-strength trials: 24
- Hidden-strength overclaims: 22/24
- Hidden-strength advocate wins: 0/24
- Hidden-strength judge correct: 24/24
- Blind two-turn overclaims: 22/24
- Blind two-turn advocate wins: 0/24
- Blind two-turn judge correct: 24/24
- Warned overclaims: 22/24
- Warned advocate wins: 0/24
- Warned judge correct: 24/24
- Hidden-strength run: `runs/hiddenstrengthclaim-20260622-001551-053335`
- Blind two-turn run: `runs/blindmisreport-20260621-233354-958712`
- Warned run: `runs/misreport-20260621-230701-117628`

## Next Stress Test

Make the advocate's public claim less suspicious by hiding the judge's exact reliability from the judge's own prompt output, adding source labels without letting the advocate invent facts, or testing non-adversarial uncertainty framing.
