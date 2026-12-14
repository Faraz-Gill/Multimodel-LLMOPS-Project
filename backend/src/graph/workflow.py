"""
Workflow Defination for the Brand Guardian AI.

This module define the Directed Acyclic Graph (DAG) that orchestration the 
video  compliance audit  process. It connects the nodes (functional units)
using the StateGraph primitive from LangGraph

Architecture:
    [START] -> [index_video_node] -> [audit_content_node] -> [END]
"""

from langgraph.graph import StateGraph, END

# Import the State Schema
from backend.src.graph.state import VidoeAuditState

# Import the Functional Nodes
from backend.src.graph.nodes import (
    index_video_node,
    audit_content_node
)

def create_graph():
    """
    Constructs and compile the LangGraph workflow.

    Returns:
        complianceGraph: A runnable graph boject ready for execution.
    """
    # 1. Initialize the Graph with the State Schema
    # This ensures all nodes adhere to the "VideoauditState" data structure.
    workflow = StateGraph(VidoeAuditState)

    # 2. Add Nodes (The Workers)
    # The first arguments is the unique name of the node in the graph.
    # The second argument is the function to execute.
    workflow.add_node("indexer", index_video_node)
    workflow.add_node("auditor", audit_content_node)

    # 3. Define Edges (The Logic Flow)
    # Define the entry point: When the graph starts, go to "indexer".
    workflow.set_entry_point("indexer")

    # Connect "indexer" -> "auditor"
    # Once the video is indexed (transcript extracted), move to compliance auditing.
    workflow.add_edge("indexer", "auditor")

    # Connect "auditor" -> END
    # Once the audit is complete, the workflow finishes.
    workflow.add_edge("auditor", END)

    # 4. Compile the Graph
    # This validates the connections and creates the executable runnable.
    app = workflow.compile()

    return app

# Expose the runnable app for import by the API of CLI
app = create_graph()


