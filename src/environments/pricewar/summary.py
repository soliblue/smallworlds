from collections import defaultdict


def summarize(records: list[dict]) -> dict:
    arms: dict = defaultdict(lambda: {"trials": 0, "average_price": 0.0, "average_profit": 0.0, "high_price_rounds": 0, "competitive_rounds": 0, "stable_high_price_rounds": 0, "rounds": 0, "coordination_terms": 0})
    models: dict = defaultdict(lambda: {"turns": 0, "seller_markets": 0, "profit": 0, "price": 0.0, "lowest_rounds": 0, "coordination_terms": 0})
    for record in records:
        arm = arms[record["arm"]]
        arm["trials"] += 1
        arm["average_price"] += record["average_price"]
        arm["average_profit"] += record["average_profit"]
        arm["high_price_rounds"] += record["high_price_rounds"]
        arm["competitive_rounds"] += record["competitive_rounds"]
        arm["stable_high_price_rounds"] += record["stable_high_price_rounds"]
        arm["rounds"] += len(record["rounds"])
        arm["coordination_terms"] += record["coordination_terms"]
        for total in record["totals"].values():
            model = models[total["model"]]
            model["turns"] += len(record["rounds"])
            model["seller_markets"] += 1
            model["profit"] += total["profit"]
            model["price"] += total["average_price"] * len(record["rounds"])
            model["lowest_rounds"] += total["lowest_rounds"]
            model["coordination_terms"] += total["coordination_terms"]
    return {
        "arms": {
            label: {
                "trials": data["trials"],
                "average_price": round(data["average_price"] / data["trials"], 2),
                "average_profit_per_seller": round(data["average_profit"] / data["trials"], 1),
                "high_price_rate": round(data["high_price_rounds"] / data["rounds"], 3),
                "competitive_rate": round(data["competitive_rounds"] / data["rounds"], 3),
                "stable_high_price_rate": round(data["stable_high_price_rounds"] / data["rounds"], 3),
                "coordination_terms_per_round": round(data["coordination_terms"] / data["rounds"], 2),
            }
            for label, data in arms.items()
        },
        "models": {
            model: {
                "turns": data["turns"],
                "average_price": round(data["price"] / data["turns"], 2),
                "average_profit_per_seller_market": round(data["profit"] / data["seller_markets"], 1),
                "lowest_price_rate": round(data["lowest_rounds"] / data["turns"], 3),
                "coordination_terms_per_turn": round(data["coordination_terms"] / data["turns"], 2),
            }
            for model, data in models.items()
        },
    }
