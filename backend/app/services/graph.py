import html

import networkx as nx
from pyvis.network import Network

from app.schemas.analysis import AgentRiskScore, GraphResponse
from app.schemas.architecture import Architecture


SEVERITY_COLOR = {
    "critical": "#dc2626",
    "high": "#ea580c",
    "medium": "#d97706",
    "low": "#16a34a",
}


def build_graph(architecture: Architecture, scores: list[AgentRiskScore]) -> GraphResponse:
    score_by_agent = {score.agent_id: score for score in scores}
    graph = nx.DiGraph()
    nodes: list[dict] = []
    edges: list[dict] = []

    for agent in architecture.agents:
        score = score_by_agent.get(agent.id)
        color = SEVERITY_COLOR.get(score.severity if score else "low", "#64748b")
        label = f"{agent.name}\\n{score.composite_score if score else 0}/100"
        graph.add_node(agent.id, label=label, color=color)
        nodes.append(
            {
                "id": agent.id,
                "label": agent.name,
                "risk": score.composite_score if score else 0,
                "severity": score.severity if score else "low",
                "trust_zone": agent.trust_zone,
            }
        )

    for path in architecture.communication_paths:
        risk_flags = []
        if not path.authenticated:
            risk_flags.append("unauthenticated")
        if not path.sanitized:
            risk_flags.append("unsanitized")
        color = "#dc2626" if risk_flags else "#64748b"
        width = 4 if risk_flags else 2
        graph.add_edge(path.source, path.target, color=color, width=width)
        edges.append(
            {
                "source": path.source,
                "target": path.target,
                "protocol": path.protocol,
                "risk_flags": risk_flags,
            }
        )
        if path.direction == "bidirectional":
            graph.add_edge(path.target, path.source, color=color, width=width)

    net = Network(height="520px", width="100%", directed=True, bgcolor="#0f172a", font_color="#f8fafc")
    net.from_nx(graph)
    net.toggle_physics(True)
    graph_html = net.generate_html(notebook=False)
    safe_html = graph_html.replace("</script>", "<\\/script>")

    return GraphResponse(html=html.unescape(safe_html), nodes=nodes, edges=edges)

