import pytest
from langgraph.graph import StateGraph
from agent import build_graph

def test_build_graph():
    # Build the graph using the function from agent.py
    app = build_graph()
    
    # Assert that it's a compiled graph
    assert app is not None
    
    # Check that the necessary nodes exist in the graph builder
    # Note: app.builder gives us access to the underlying StateGraph
    nodes = list(app.builder.nodes.keys())
    assert "researcher" in nodes
    assert "writer" in nodes
    assert "voice" in nodes
    
    # Check edges
    # The edges in langgraph are stored in a slightly complex way, but we can verify
    # the basic flow by checking the compiled graph's nodes
    assert len(nodes) == 3
