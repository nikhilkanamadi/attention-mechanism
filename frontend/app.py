import requests
import streamlit as st

API_URL = "http://localhost:8001"

PAPER_METADATA = {
    "self_attention": {
        "title": "Attention Is All You Need",
        "authors": "Vaswani et al., 2017",
        "summary": "A landmark paper introducing transformer self-attention for modeling token relationships without recurrence.",
        "url": "https://arxiv.org/abs/1706.03762",
    },
    "cross_attention": {
        "title": "Attention Is All You Need",
        "authors": "Vaswani et al., 2017",
        "summary": "Defines cross-attention for query-context alignment within transformer encoder-decoder architectures.",
        "url": "https://arxiv.org/abs/1706.03762",
    },
    "temporal_attention": {
        "title": "Neural Machine Translation by Jointly Learning to Align and Translate",
        "authors": "Bahdanau et al., 2015",
        "summary": "Demonstrates dynamic attention over time steps, allowing models to focus on relevant positions in a sequence.",
        "url": "https://arxiv.org/abs/1409.0473",
    },
    "graph_attention": {
        "title": "Graph Attention Networks",
        "authors": "Velickovic et al., 2018",
        "summary": "Introduces attention-based message passing for graphs, where nodes attend over neighbor features.",
        "url": "https://arxiv.org/abs/1710.10903",
    },
    "sparse_attention": {
        "title": "Generating Long Sequences with Sparse Transformers",
        "authors": "Child et al., 2019",
        "summary": "Explains sparse attention patterns that make transformers scalable to long sequences.",
        "url": "https://arxiv.org/abs/1904.10509",
    },
}


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            color-scheme: dark;
            color: #e6f0ff;
            font-family: Inter, system-ui, sans-serif;
        }
        .stApp {
            background: radial-gradient(circle at top left, rgba(99, 102, 241, 0.18), transparent 24%),
                        radial-gradient(circle at bottom right, rgba(16, 185, 129, 0.16), transparent 28%),
                        linear-gradient(180deg, #111827 0%, #0b1220 100%);
            color: #e6f0ff;
        }
        .hero-card,
        .panel-card,
        .result-card {
            border-radius: 28px;
            background: rgba(15, 23, 42, 0.78);
            border: 1px solid rgba(148, 163, 184, 0.10);
            box-shadow: 0 24px 80px rgba(15, 23, 42, 0.35);
            padding: 2rem;
        }
        .hero-card h1 {
            margin-bottom: 0.5rem;
            font-size: clamp(2.8rem, 4vw, 4.2rem);
            line-height: 1.02;
            color: #ffffff;
            text-shadow: 0 0 28px rgba(255, 255, 255, 0.18);
        }
        .hero-card p {
            color: #dbeafe;
            font-size: 1.05rem;
            margin-top: 0.5rem;
            margin-bottom: 1.5rem;
            opacity: 0.92;
        }
        .stButton>button {
            font-size: 0.98rem;
            border-radius: 999px;
            background: linear-gradient(135deg, #6366f1 0%, #10b981 100%);
            color: #f8fafc;
            border: none;
            padding: 0.95rem 1.8rem;
            font-weight: 800;
            cursor: pointer;
            letter-spacing: 0.03em;
            transition: transform 0.22s ease, box-shadow 0.22s ease, filter 0.22s ease;
            box-shadow: 0 20px 50px rgba(16, 185, 129, 0.18);
        }
        .stButton>button:hover {
            transform: translateY(-1px);
            box-shadow: 0 24px 64px rgba(16, 185, 129, 0.28);
            filter: brightness(1.06);
        }
        .stButton>button:focus-visible {
            outline: 2px solid rgba(99, 102, 241, 0.85);
            outline-offset: 3px;
        }
        .matrix-table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 1rem;
            font-size: 0.95rem;
        }
        .matrix-table th,
        .matrix-table td {
            padding: 0.9rem 0.8rem;
            border: 1px solid rgba(148, 163, 184, 0.15);
            text-align: center;
        }
        .matrix-table th {
            background: rgba(148, 163, 184, 0.08);
            color: #f8fafc;
        }
        .matrix-table td {
            background: rgba(30, 41, 59, 0.65);
            color: #e2e8f0;
        }
        .result-label {
            color: #e2e8f0;
            margin-bottom: 0.45rem;
            font-weight: 700;
        }
        .metric-pill {
            display: inline-flex;
            gap: 0.5rem;
            align-items: center;
            background: rgba(255, 255, 255, 0.08);
            border: 1px solid rgba(148, 163, 184, 0.15);
            border-radius: 999px;
            padding: 0.6rem 0.9rem;
            margin-right: 0.5rem;
            margin-top: 0.5rem;
            color: #dbeafe;
        }
        .step-card {
            background: rgba(15, 23, 42, 0.90);
            border: 1px solid rgba(148, 163, 184, 0.12);
            border-radius: 20px;
            padding: 1rem 1.2rem;
            margin-bottom: 1rem;
        }
        .step-card h4 {
            margin: 0 0 0.35rem 0;
            color: #e2e8f0;
        }
        .step-card p {
            margin: 0;
            color: #cbd5e1;
            line-height: 1.5;
        }
        .step-card code {
            display: block;
            margin-top: 0.75rem;
            background: rgba(148, 163, 184, 0.10);
            color: #dbeafe;
            padding: 0.75rem;
            border-radius: 14px;
            white-space: pre-wrap;
        }
        div[data-testid="column"] > div[data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(15, 23, 42, 0.92);
            border: 1px solid rgba(148, 163, 184, 0.15);
            border-radius: 28px;
            padding: 1.6rem;
            box-shadow: 0 24px 80px rgba(15, 23, 42, 0.25);
            overflow: hidden;
            box-sizing: border-box;
            margin-bottom: 1rem;
        }
        div[data-testid="column"] > div[data-testid="stVerticalBlockBorderWrapper"] .stMarkdown {
            margin: 0;
            width: 100% !important;
        }
        .result-card {
            display: block;
            width: 100%;
            overflow: hidden;
            box-sizing: border-box;
        }
        .paper-card {
            background: rgba(31, 41, 55, 0.92);
            border: 1px solid rgba(148, 163, 184, 0.14);
            border-radius: 22px;
            padding: 1.4rem;
            margin-bottom: 1.5rem;
        }
        .paper-card h4 {
            margin: 0 0 0.45rem 0;
            color: #f8fafc;
        }
        .paper-card p {
            margin: 0.35rem 0;
            color: #cbd5e1;
            line-height: 1.6;
        }
        .paper-card a {
            color: #93c5fd;
            text-decoration: none;
        }
        .paper-card a:hover {
            text-decoration: underline;
        }
        .mode-info-card {
            background: rgba(30, 41, 59, 0.95);
            border: 1px solid rgba(148, 163, 184, 0.16);
            border-radius: 24px;
            padding: 1.2rem;
            margin-top: 1rem;
            margin-bottom: 1rem;
        }
        .mode-info-card h4 {
            margin: 0 0 0.45rem 0;
            color: #f8fafc;
        }
        .mode-info-card p {
            margin: 0.35rem 0;
            color: #cbd5e1;
            line-height: 1.55;
        }
        .mode-info-card a {
            color: #93c5fd;
            text-decoration: none;
        }
        .mode-info-card a:hover {
            text-decoration: underline;
        }
        .sidebar .stTextInput > label,
        .sidebar .stTextArea > label,
        .sidebar .stNumberInput > label,
        .sidebar .stSelectbox > label {
            color: #e2e8f0;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_matrix(result: dict) -> None:
    labels = result.get("labels", {})
    rows = labels.get("rows", [])
    cols = labels.get("cols", [])
    matrix = result.get("matrix", [])
    if not rows or not cols or not matrix:
        st.write("No matrix data available.")
        return

    html_rows = []
    for row_label, row_values in zip(rows, matrix):
        cells = "".join(f"<td>{value:.2f}</td>" for value in row_values)
        html_rows.append(f"<tr><th>{row_label}</th>{cells}</tr>")

    header_cells = "".join(f"<th>{col}</th>" for col in cols)
    html = f"""
    <div class='result-card'>
      <div class='result-label'>Attention matrix</div>
      <table class='matrix-table'>
        <thead><tr><th></th>{header_cells}</tr></thead>
        <tbody>{''.join(html_rows)}</tbody>
      </table>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def render_temporal(result: dict) -> None:
    values = result.get("values", [])
    weights = result.get("weights", [])
    st.write("### Temporal attention")
    if values:
        rows = "".join(
            f"<tr><td>{idx + 1}</td><td>{value:.2f}</td><td>{weights[idx]:.2f}</td></tr>"
            for idx, value in enumerate(values)
        )
        st.markdown(
            f"""
            <div class='result-card'>
                <div class='result-label'>Temporal attention sequence</div>
                <table class='matrix-table'>
                    <thead><tr><th>Step</th><th>Value</th><th>Weight</th></tr></thead>
                    <tbody>{rows}</tbody>
                </table>
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.write("No temporal data available.")

    st.markdown(
        """
        <div class='result-card'>
            <div class='result-label'>Temporal attention summary</div>
            <div class='metric-pill'>Steps: {}</div>
            <div class='metric-pill'>Weights: {}</div>
        </div>
        """.format(len(values), ", ".join(f"{v:.2f}" for v in weights)), unsafe_allow_html=True)


def render_graph(result: dict) -> None:
    nodes = result.get("labels", {}).get("nodes", [])
    matrix = result.get("matrix", [])
    edges = result.get("edges", [])

    st.markdown("""
        <div class='result-card'>
            <div class='result-label'>Graph Attention</div>
            <div class='metric-pill'>Nodes: {}</div>
            <div class='metric-pill'>Edges: {}</div>
        </div>
    """.format(
        ", ".join(nodes) if nodes else "—",
        ", ".join([f"{src}↔{dst}" for src, dst in edges]) if edges else "—",
    ), unsafe_allow_html=True)

    if matrix:
        render_matrix({"labels": {"rows": nodes, "cols": nodes}, "matrix": matrix})


def render_steps(result: dict) -> None:
    steps = result.get("steps", [])
    if not steps:
        return

    step_html = ["<div class='result-card'>", "<div class='result-label'>Computation steps</div>"]
    for step in steps:
        title = step.get("title", "Step")
        detail = step.get("detail", "")
        data = step.get("data", {})
        text = f"<div class='step-card'><h4>{title}</h4><p>{detail}</p>"
        if data:
            formatted = "<br>".join(
                f"<strong>{key}:</strong> <code>{value}</code>" for key, value in data.items()
            )
            text += f"{formatted}"
        text += "</div>"
        step_html.append(text)
    step_html.append("</div>")
    st.markdown("".join(step_html), unsafe_allow_html=True)


def render_paper_info(result: dict) -> None:
    paper = result.get("paper")
    if not paper:
        return
    title = paper.get("title", "Paper reference")
    authors = paper.get("authors", "Unknown")
    summary = paper.get("summary", "")
    url = paper.get("url", "")
    st.markdown(
        f"""
        <div class='paper-card'>
            <h4>{title}</h4>
            <p><strong>{authors}</strong></p>
            <p>{summary}</p>
            <p><a href='{url}' target='_blank'>View paper</a></p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_mode_reference(mode: str) -> None:
    reference = PAPER_METADATA.get(mode)
    if not reference:
        return
    st.markdown(
        f"""
        <div class='mode-info-card'>
            <h4>Mode reference</h4>
            <p><strong>{reference['title']}</strong> — {reference['authors']}</p>
            <p>{reference['summary']}</p>
            <p><a href='{reference['url']}' target='_blank'>Open paper</a></p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(page_title="Attention Visualizer", layout="wide")
    inject_styles()

    st.markdown(
        """
        <div class='hero-card'>
            <h1>Attention visualizer</h1>
            <p>Interactively compare attention mechanisms with a modern dashboard UI inspired by uiverse design.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    left, right = st.columns([1, 1.5], gap="large")

    with left:
        st.subheader("Inputs")
        mode = st.selectbox(
            "Attention mechanism",
            [
                "self_attention",
                "cross_attention",
                "temporal_attention",
                "graph_attention",
                "sparse_attention",
            ],
        )

        render_mode_reference(mode)

        payload = {"mode": mode}
        if mode == "self_attention":
            payload["text"] = st.text_area("Input text", "The quick brown fox jumps over the lazy dog")
        elif mode == "cross_attention":
            payload["question"] = st.text_input("Question", "What is the animal doing?")
            payload["context"] = st.text_area(
                "Context",
                "The quick brown fox jumps over the lazy dog in the sunny field.",
            )
        elif mode == "temporal_attention":
            payload["series"] = st.text_area(
                "Time series values (comma-separated)", "0.1, 0.5, -0.3, 1.2, 0.0, 0.8"
            )
        elif mode == "graph_attention":
            payload["nodes"] = st.text_input("Nodes (comma-separated)", "A, B, C, D")
            payload["edges"] = st.text_area(
                "Edges (one per line, e.g. A,B)", "A,B\nB,C\nC,D"
            )
        elif mode == "sparse_attention":
            payload["sequence"] = st.text_area(
                "Input sequence", "The quick brown fox jumps over the lazy dog"
            )
            payload["top_k"] = st.number_input("Top K tokens", min_value=1, max_value=10, value=5)

        if st.button("Analyze", key="run-analysis"):
            try:
                response = requests.post(f"{API_URL}/analyze", json=payload, timeout=10)
                response.raise_for_status()
                data = response.json()
                st.session_state["last_result"] = {"mode": data["mode"], "result": data["result"]}
                st.success(f"Analysis completed: {data['mode']}")
            except requests.RequestException as exc:
                st.error(f"Failed to contact backend: {exc}")
            except ValueError:
                st.error("Invalid response from backend.")

    with right:
        st.subheader("Results")
        last_result = st.session_state.get("last_result")
        if last_result:
            result = last_result["result"]
            mode = last_result["mode"]
            if mode == "temporal_attention":
                render_temporal(result)
            elif mode == "graph_attention":
                render_graph(result)
            else:
                render_matrix(result)
            render_steps(result)
            render_paper_info(result)


main()
