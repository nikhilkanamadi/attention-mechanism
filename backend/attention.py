import numpy as np
from typing import Any, Dict, List, Tuple


def tokenize(text: str) -> List[str]:
    return [token.strip() for token in text.replace("\n", " ").split() if token.strip()]


def normalize(scores: np.ndarray) -> List[List[float]]:
    flat = scores.astype(float)
    total = float(flat.sum())
    if total == 0:
        return np.full_like(flat, 1.0 / flat.size).tolist()
    return (flat / total).tolist()


def overlap_score(a: str, b: str) -> float:
    return float(len(set(a.lower()) & set(b.lower()))) + 1.0


def format_matrix(matrix: np.ndarray, row_labels: List[str], col_labels: List[str]) -> Dict[str, Any]:
    return {
        "labels": {
            "rows": row_labels,
            "cols": col_labels,
        },
        "matrix": matrix.tolist(),
    }


def paper_reference(mode: str) -> Dict[str, str]:
    references = {
        "self_attention": {
            "title": "Attention Is All You Need",
            "authors": "Vaswani et al., 2017",
            "summary": "Introduces transformer self-attention as a mechanism to compute token relationships within a sequence without recurrence.",
            "url": "https://arxiv.org/abs/1706.03762",
        },
        "cross_attention": {
            "title": "Attention Is All You Need",
            "authors": "Vaswani et al., 2017",
            "summary": "Defines cross-attention for query-context alignment and shows how transformers use it for encoder-decoder communication.",
            "url": "https://arxiv.org/abs/1706.03762",
        },
        "temporal_attention": {
            "title": "Neural Machine Translation by Jointly Learning to Align and Translate",
            "authors": "Bahdanau et al., 2015",
            "summary": "Presents an attention mechanism that weights time steps dynamically, allowing models to focus on relevant sequence positions.",
            "url": "https://arxiv.org/abs/1409.0473",
        },
        "graph_attention": {
            "title": "Graph Attention Networks",
            "authors": "Velickovic et al., 2018",
            "summary": "Introduces attention-based message passing for graphs, where node features attend over neighbors with learned weights.",
            "url": "https://arxiv.org/abs/1710.10903",
        },
        "sparse_attention": {
            "title": "Generating Long Sequences with Sparse Transformers",
            "authors": "Child et al., 2019",
            "summary": "Shows how sparse attention can scale transformers to very long sequences by restricting attention patterns.",
            "url": "https://arxiv.org/abs/1904.10509",
        },
    }
    return references.get(mode, {
        "title": "Attention mechanism",
        "authors": "Various",
        "summary": "Attention assigns importance weights to elements in a sequence or graph.",
        "url": "https://en.wikipedia.org/wiki/Attention_(machine_learning)",
    })


def self_attention(text: str) -> Dict[str, Any]:
    tokens = tokenize(text)
    if not tokens:
        tokens = ["<empty>"]

    steps = [
        {
            "title": "Tokenization",
            "detail": f"Split input text into {len(tokens)} tokens.",
            "data": {"tokens": tokens},
        }
    ]

    n = len(tokens)
    scores = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            scores[i, j] = overlap_score(tokens[i], tokens[j])

    steps.append(
        {
            "title": "Pairwise scoring",
            "detail": "Compute token-to-token overlap scores for the attention matrix.",
            "data": {"scores": scores.tolist()},
        }
    )

    matrix = format_matrix(scores, tokens, tokens)
    matrix["steps"] = steps
    matrix["paper"] = paper_reference("self_attention")
    return matrix


def cross_attention(question: str, context: str) -> Dict[str, Any]:
    query_tokens = tokenize(question)
    context_tokens = tokenize(context)
    if not query_tokens:
        query_tokens = ["<query>"]
    if not context_tokens:
        context_tokens = ["<context>"]

    steps = [
        {
            "title": "Question tokenization",
            "detail": f"Parsed {len(query_tokens)} query tokens.",
            "data": {"query_tokens": query_tokens},
        },
        {
            "title": "Context tokenization",
            "detail": f"Parsed {len(context_tokens)} context tokens.",
            "data": {"context_tokens": context_tokens},
        },
    ]

    scores = np.zeros((len(query_tokens), len(context_tokens)), dtype=float)
    for i, q in enumerate(query_tokens):
        for j, c in enumerate(context_tokens):
            scores[i, j] = overlap_score(q, c)

    steps.append(
        {
            "title": "Cross attention scoring",
            "detail": "Align query tokens against context tokens using overlap score.",
            "data": {"scores": scores.tolist()},
        }
    )

    matrix = format_matrix(scores, query_tokens, context_tokens)
    matrix["steps"] = steps
    matrix["paper"] = paper_reference("cross_attention")
    return matrix


def temporal_attention(series: str) -> Dict[str, Any]:
    values = []
    for part in series.split(","):
        try:
            values.append(float(part.strip()))
        except ValueError:
            continue
    if not values:
        values = [0.0]

    steps = [
        {
            "title": "Series parsing",
            "detail": f"Parsed {len(values)} numeric values from the input series.",
            "data": {"values": values},
        }
    ]

    weights = np.abs(np.array(values, dtype=float))
    steps.append(
        {
            "title": "Absolute weighting",
            "detail": "Convert values to absolute weights before normalization.",
            "data": {"absolute_weights": weights.tolist()},
        }
    )

    if weights.sum() == 0.0:
        weights = np.ones_like(weights)

    normalized = weights / weights.sum()
    steps.append(
        {
            "title": "Normalization",
            "detail": "Normalize weights so they sum to 1.",
            "data": {"normalized_weights": normalized.tolist()},
        }
    )

    labels = [f"t{i}" for i in range(len(normalized))]
    return {
        "labels": {"steps": labels},
        "weights": normalized.tolist(),
        "values": values,
        "steps": steps,
        "paper": paper_reference("temporal_attention"),
    }


def graph_attention(nodes: str, edges: str) -> Dict[str, Any]:
    node_list = [n.strip() for n in nodes.split(",") if n.strip()]
    if not node_list:
        node_list = ["A", "B"]
    index = {node: idx for idx, node in enumerate(node_list)}

    steps = [
        {
            "title": "Node parsing",
            "detail": f"Detected {len(node_list)} nodes from the input.",
            "data": {"nodes": node_list},
        }
    ]

    score = np.zeros((len(node_list), len(node_list)), dtype=float)
    edge_list = []
    for line in edges.split("\n"):
        line = line.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.replace("-", ",").replace(" ", "").split(",") if p.strip()]
        if len(parts) < 2:
            continue
        src, dst = parts[0], parts[1]
        if src in index and dst in index:
            score[index[src], index[dst]] = 1.0
            score[index[dst], index[src]] = 1.0
            edge_list.append((src, dst))

    steps.append(
        {
            "title": "Edge construction",
            "detail": f"Built graph edges and adjacency matrix from {len(edge_list)} connections.",
            "data": {"edges": edge_list},
        }
    )

    for node in node_list:
        if score[index[node]].sum() == 0:
            score[index[node], index[node]] = 1.0

    steps.append(
        {
            "title": "Isolation handling",
            "detail": "Assigned self-loop weights for isolated nodes.",
            "data": {"adjacency_matrix": score.tolist()},
        }
    )

    return {
        "labels": {"nodes": node_list},
        "matrix": score.tolist(),
        "edges": edge_list,
        "steps": steps,
        "paper": paper_reference("graph_attention"),
    }


def sparse_attention(sequence: str, top_k: int = 5) -> Dict[str, Any]:
    tokens = tokenize(sequence)
    if not tokens:
        tokens = ["<empty>"]

    lengths = np.array([len(token) for token in tokens], dtype=float)
    ranks = np.argsort(-lengths)
    selected = set(ranks[: max(1, min(top_k, len(tokens)))].tolist())

    steps = [
        {
            "title": "Tokenization",
            "detail": f"Tokenized sequence into {len(tokens)} elements.",
            "data": {"tokens": tokens},
        },
        {
            "title": "Top token selection",
            "detail": f"Selected top {len(selected)} tokens by length for sparse attention.",
            "data": {"selected_indices": sorted(selected), "selected_tokens": [tokens[i] for i in sorted(selected)]},
        },
    ]

    n = len(tokens)
    score = np.zeros((n, n), dtype=float)
    for i in range(n):
        for j in range(n):
            if i in selected or j in selected:
                score[i, j] = overlap_score(tokens[i], tokens[j])

    matrix = format_matrix(score, tokens, tokens)
    matrix["steps"] = steps
    matrix["paper"] = paper_reference("sparse_attention")
    return matrix


def analyze_request(payload: Dict[str, Any]) -> Dict[str, Any]:
    mode = payload.get("mode", "self_attention")
    if mode == "self_attention":
        return {"mode": mode, "result": self_attention(payload.get("text", ""))}
    if mode == "cross_attention":
        return {
            "mode": mode,
            "result": cross_attention(payload.get("question", ""), payload.get("context", "")),
        }
    if mode == "temporal_attention":
        return {"mode": mode, "result": temporal_attention(payload.get("series", ""))}
    if mode == "graph_attention":
        return {"mode": mode, "result": graph_attention(payload.get("nodes", ""), payload.get("edges", ""))}
    if mode == "sparse_attention":
        return {
            "mode": mode,
            "result": sparse_attention(payload.get("sequence", ""), int(payload.get("top_k", 5) or 5)),
        }
    return {"mode": mode, "error": "Unsupported mode"}
