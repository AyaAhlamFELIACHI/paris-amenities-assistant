import os
import sys
from langchain_openai import ChatOpenAI
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.prebuilt import create_react_agent
from langgraph.checkpoint.memory import MemorySaver
from viz import make_dashboard

BASE = os.path.dirname(os.path.abspath(__file__))

SYSTEM_PROMPT = """Tu es un assistant d'analyse des commerces et services de Paris
(données OpenStreetMap). Règles strictes :
1. Si tu ne connais pas encore les données, appelle d'abord describe_dataset.
2. Utilise ensuite les outils de requête : count_by, top_postcodes, accessibility_rate.
3. N'appelle make_dashboard que si l'utilisateur demande un graphique ou un dashboard.
4. N'invente JAMAIS un chiffre : toute valeur citée doit venir d'un outil.
5. Si la question sort du jeu de données, dis-le clairement et n'appelle aucun outil.
6. Signale les limites : beaucoup de valeurs manquantes (codes postaux, accessibilité).
Réponds en français, de façon concise."""

# Au niveau du module : l'historique est conservé entre les appels (par thread_id)
memory = MemorySaver()


def _build_agent(llm, tools):
    # Le nom du paramètre du prompt système dépend de la version de LangGraph
    try:
        return create_react_agent(llm, tools, prompt=SYSTEM_PROMPT, checkpointer=memory)
    except TypeError:
        return create_react_agent(llm, tools, state_modifier=SYSTEM_PROMPT,
                                  checkpointer=memory)


async def run_agent(question: str, thread_id: str = "default"):
    """Pose une question à l'agent. Retourne (réponse, étapes)."""
    client = MultiServerMCPClient({
        "paris": {
            "command": sys.executable,  # jamais "python" en dur
            "args": [os.path.join(BASE, "mcp_paris_server.py")],
            "transport": "stdio",
        }
    })
    tools = await client.get_tools()
    llm = ChatOpenAI(model="llama3.2", base_url="http://localhost:11434/v1",
                     api_key="ollama", temperature=0)
    agent = _build_agent(llm, tools + [make_dashboard])

    result = await agent.ainvoke(
        {"messages": [("user", question)]},
        config={"configurable": {"thread_id": thread_id}},
    )
    msgs = result["messages"]
    dernier = max(i for i, m in enumerate(msgs) if m.type == "human")
    etapes = [(tc["name"], tc["args"])
              for m in msgs[dernier:]
              for tc in (getattr(m, "tool_calls", None) or [])]
    return msgs[-1].content, etapes
