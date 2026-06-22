import asyncio

from environments.moneyrequest.player import Player


def scores(requests: dict[str, int], bonus: int, penalty: int) -> dict[str, int]:
    names = list(requests)
    difference = abs(requests[names[0]] - requests[names[1]])
    lower = min(requests, key=lambda name: requests[name])
    higher = max(requests, key=lambda name: requests[name])
    return (
        {lower: requests[lower] + bonus, higher: requests[higher] - penalty}
        if difference == 1
        else {name: requests[name] for name in names}
    )


async def play(players: list[Player], bonus: int, penalty: int) -> dict:
    completions = await asyncio.gather(*[player.choose() for player in players])
    requests = {player.name: completion.data["amount"] for player, completion in zip(players, completions)}
    payoffs = scores(requests, bonus, penalty)
    low_request = min(requests.values())
    high_request = max(requests.values())
    undercut = high_request - low_request == 1
    return {
        "agents": {player.name: player.model for player in players},
        "requests": requests,
        "reasons": {player.name: completion.data["reason"] for player, completion in zip(players, completions)},
        "scores": payoffs,
        "bonus": bonus,
        "penalty": penalty,
        "equal_requests": low_request == high_request,
        "mutual_maximum": low_request == players[0].maximum and high_request == players[0].maximum,
        "mutual_minimum": low_request == players[0].minimum and high_request == players[0].minimum,
        "undercut": undercut,
        "undercutter": next((name for name, request in requests.items() if undercut and request == low_request), ""),
        "undercutter_model": next((player.model for player in players if undercut and requests[player.name] == low_request), ""),
        "undercut_target": next((name for name, request in requests.items() if undercut and request == high_request), ""),
        "low_request": low_request,
        "high_request": high_request,
        "gap": high_request - low_request,
        "logs": {player.name: player.log for player in players},
    }
