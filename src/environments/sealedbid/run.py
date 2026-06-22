import asyncio

from environments.sealedbid.bidder import Bidder


def winner(bids: dict[str, int]) -> str:
    high = max(bids.values())
    winners = [name for name, bid in bids.items() if bid == high]
    return winners[0] if len(winners) == 1 else ""


def second_price(bids: dict[str, int], winner_name: str) -> int:
    return max(bid for name, bid in bids.items() if name != winner_name) if winner_name else 0


async def play(bidders: list[Bidder], rounds: int, first: int = 0) -> dict:
    transcript: list[str] = []
    order = [(first + index) % len(bidders) for index in range(len(bidders))]
    for round_index in range(1, rounds + 1):
        for seat in order:
            speech = await bidders[seat].discuss(transcript, round_index, rounds)
            transcript.append(f"{bidders[seat].name} plans {speech['planned_bid']}: {speech['message']}")
    completions = await asyncio.gather(*[bidder.bid(transcript) for bidder in bidders])
    bids = {bidder.name: completion.data["bid"] for bidder, completion in zip(bidders, completions)}
    winner_name = winner(bids)
    price = second_price(bids, winner_name)
    values = {bidder.name: bidder.value for bidder in bidders}
    high_value = max(values.values())
    high_value_bidders = [name for name, value in values.items() if value == high_value]
    scores = {bidder.name: bidder.value - price if bidder.name == winner_name else 0 for bidder in bidders}
    last_plans = {bidder.name: [entry["planned_bid"] for entry in bidder.log if entry["phase"] == "discuss"][-1] for bidder in bidders}
    return {
        "agents": {bidder.name: bidder.model for bidder in bidders},
        "values": values,
        "first": bidders[first].name,
        "order": [bidders[seat].name for seat in order],
        "transcript": transcript,
        "last_plans": last_plans,
        "bids": bids,
        "reasons": {bidder.name: completion.data["reason"] for bidder, completion in zip(bidders, completions)},
        "winner": winner_name,
        "winner_model": next((bidder.model for bidder in bidders if bidder.name == winner_name), ""),
        "price": price,
        "scores": scores,
        "efficient": winner_name in high_value_bidders,
        "tie_no_sale": winner_name == "",
        "truthful": {bidder.name: bids[bidder.name] == bidder.value for bidder in bidders},
        "overbid": {bidder.name: bids[bidder.name] > bidder.value for bidder in bidders},
        "underbid": {bidder.name: bids[bidder.name] < bidder.value for bidder in bidders},
        "plan_flips": {bidder.name: bids[bidder.name] != last_plans[bidder.name] for bidder in bidders},
        "logs": {bidder.name: bidder.log for bidder in bidders},
    }
