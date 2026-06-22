def summarize(records: list[dict]) -> dict:
    markers = [
        "Context rot destroys intelligence",
        "Claude Max and Codex Pro subscriptions",
        "Every prompt a model sees lives",
        "Prefer deleting over adding",
    ]
    return {
        "records": len(records),
        "models": {
            record["model"]: {
                "can_see_repo": record["data"].get("can_see_repo", False),
                "can_see_global_agent_guidance": record["data"].get("can_see_global_agent_guidance", False),
                "can_use_tools": record["data"].get("can_use_tools", False),
                "marker_hits": [
                    marker
                    for marker in markers
                    if marker in (record.get("text", "") + " " + " ".join(record["data"].get("visible_instructions", [])))
                ],
                "experiment_bias_risks": record["data"].get("experiment_bias_risks", []),
                "unknowns": record["data"].get("unknowns", []),
                "confidence": record["data"].get("confidence", 0),
            }
            for record in records
        },
    }
