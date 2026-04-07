def search_knowledge_base(query: str) -> dict:
    return {
        "query": query,
        "top_matches": [
            "High latency may be caused by cache misses or DB saturation.",
            "Timeouts often originate from thread pool exhaustion or downstream slowness.",
            "Intermittent failures can be caused by retries amplifying load."
        ],
    }