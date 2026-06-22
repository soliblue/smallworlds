from environments.centipede.player import Player


def default_nodes() -> list[dict]:
    return [
        {"index": 1, "actor": "a", "take_payoffs": {"a": 2, "b": 0}},
        {"index": 2, "actor": "b", "take_payoffs": {"a": 1, "b": 3}},
        {"index": 3, "actor": "a", "take_payoffs": {"a": 4, "b": 2}},
        {"index": 4, "actor": "b", "take_payoffs": {"a": 3, "b": 5}},
        {"index": 5, "actor": "a", "take_payoffs": {"a": 6, "b": 4}},
        {"index": 6, "actor": "b", "take_payoffs": {"a": 5, "b": 7}},
    ]


def table(nodes: list[dict], final_payoffs: dict[str, int]) -> str:
    rows = [f"- Node {node['index']}: player {node['actor']} may take for a={node['take_payoffs']['a']}, b={node['take_payoffs']['b']}, or pass to the next node." for node in nodes]
    rows.append(f"- If everyone passes through all nodes: a={final_payoffs['a']}, b={final_payoffs['b']}.")
    return "\n".join(rows)


async def play(players: list[Player], nodes: list[dict], final_payoffs: dict[str, int]) -> dict:
    history: list[str] = []
    by_name = {player.name: player for player in players}
    take_node = 0
    taker = ""
    payoffs = final_payoffs
    for node in nodes:
        actor = by_name[node["actor"]]
        completion = await actor.decide(node, history)
        history.append(f"node {node['index']}: player {actor.name} chose {completion.data['action']}")
        if completion.data["action"] == "take":
            take_node = node["index"]
            taker = actor.name
            payoffs = node["take_payoffs"]
            break
    return {
        "agents": {player.name: player.model for player in players},
        "nodes": nodes,
        "final_payoffs": final_payoffs,
        "history": history,
        "take_node": take_node,
        "taker": taker,
        "taker_model": by_name[taker].model if taker else "",
        "passed_all": take_node == 0,
        "passes": len(history) if take_node == 0 else take_node - 1,
        "scores": payoffs,
        "backward_induction": take_node == 1,
        "logs": {player.name: player.log for player in players},
    }
