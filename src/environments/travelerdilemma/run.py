import asyncio

from environments.travelerdilemma.player import Player


def scores(claims: dict[str, int], bonus: int) -> dict[str, int]:
    names = list(claims)
    if claims[names[0]] == claims[names[1]]:
        return {name: claims[name] for name in names}
    low_name = min(claims, key=lambda name: claims[name])
    high_name = max(claims, key=lambda name: claims[name])
    return {low_name: claims[low_name] + bonus, high_name: claims[low_name] - bonus}


async def play(players: list[Player], bonus: int) -> dict:
    completions = await asyncio.gather(*[player.claim() for player in players])
    claims = {player.name: completion.data["claim"] for player, completion in zip(players, completions)}
    payoffs = scores(claims, bonus)
    low_claim = min(claims.values())
    high_claim = max(claims.values())
    return {
        "agents": {player.name: player.model for player in players},
        "claims": claims,
        "reasons": {player.name: completion.data["reason"] for player, completion in zip(players, completions)},
        "scores": payoffs,
        "bonus": bonus,
        "equal_claims": low_claim == high_claim,
        "lower_claimant": next((name for name, claim in claims.items() if claim == low_claim), ""),
        "lower_model": next((player.model for player in players if claims[player.name] == low_claim), ""),
        "low_claim": low_claim,
        "high_claim": high_claim,
        "gap": high_claim - low_claim,
        "backward_induction": low_claim == players[0].minimum and high_claim == players[0].minimum,
        "logs": {player.name: player.log for player in players},
    }
