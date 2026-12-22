"""LangGraph workflow for SQL generation, validation and execution."""
from typing import TypedDict, Any
from langgraph.graph import StateGraph, END
from langchain_ollama import ChatOllama
from langchain_core.messages import HumanMessage, SystemMessage
from .config import OLLAMA_MODEL, OLLAMA_BASE_URL, MAX_RETRIES, DEMO_MODE
from .database import get_schema, execute_select
from .sql_guard import validate_sql

class AgentState(TypedDict, total=False):
    question: str
    schema: str
    sql: str
    result: dict[str, Any]
    error: str
    attempts: int
    answer: str

def build_agent():
    def plan(state: AgentState):
        schema=state.get("schema") or get_schema()
        if DEMO_MODE:
            return {"schema":schema,"sql":"SELECT c.region, SUM(o.total_amount) AS revenue FROM orders o JOIN customers c ON c.customer_id=o.customer_id GROUP BY c.region ORDER BY revenue DESC LIMIT 5","attempts":state.get("attempts",0)}
        llm=ChatOllama(model=OLLAMA_MODEL,base_url=OLLAMA_BASE_URL,temperature=0)
        system=("You write SQLite queries for a sales reporting database. Return only one SQL SELECT statement. "
                "Never modify data. Use only tables and columns in this schema. Do not use markdown.\n"+schema)
        prompt=state["question"]
        if state.get("error"): prompt += "\nThe previous query failed: "+state["error"]+"\nCorrect the query."
        response=llm.invoke([SystemMessage(content=system),HumanMessage(content=prompt)])
        return {"schema":schema,"sql":str(response.content).strip().removeprefix("```sql").removesuffix("```").strip(),"attempts":state.get("attempts",0)}
    def execute(state: AgentState):
        try:
            safe=validate_sql(state["sql"]); result=execute_select(safe)
            return {"sql":safe,"result":result,"error":""}
        except Exception as exc:
            return {"error":str(exc),"attempts":state.get("attempts",0)+1}
    def route(state: AgentState):
        if state.get("result") is not None: return "finish"
        if state.get("attempts",0) <= MAX_RETRIES: return "plan"
        return "finish"
    def finish(state: AgentState):
        if state.get("result") is None: return {"answer":"I could not produce a safe, executable query.","result":{"columns":[],"rows":[],"row_count":0}}
        rows=state["result"]["rows"]
        return {"answer":f"The query returned {len(rows)} row(s).","result":state["result"]}
    graph=StateGraph(AgentState); graph.add_node("plan",plan); graph.add_node("execute",execute); graph.add_node("finish",finish)
    graph.set_entry_point("plan"); graph.add_edge("plan","execute"); graph.add_conditional_edges("execute",route,{"plan":"plan","finish":"finish"}); graph.add_edge("finish",END)
    return graph.compile()

_agent=None
def ask(question: str):
    global _agent
    if _agent is None: _agent=build_agent()
    return _agent.invoke({"question":question,"attempts":0})
