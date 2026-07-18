from __future__ import annotations
from typing import TypedDict
from langgraph.graph import END, START, StateGraph
from app.models.schemas import Product, Requirements
from app.services.bedrock import BedrockService
from app.services.exa import ExaService


class ShoppingState(TypedDict, total=False):
    query: str
    max_results: int
    requirements: dict
    search_results: list[dict]
    products: list[dict]
    recommendation: str
    trace: list[str]


def _trace(state: ShoppingState, message: str) -> list[str]:
    return [*state.get("trace", []), message]


def parse_requirements(state: ShoppingState) -> ShoppingState:
    prompt = f"""
Extract shopping requirements from this request: {state['query']}
Return JSON only with: category, budget, currency, must_have, preferences.
Use null when budget is unknown. Arrays must contain short strings.
"""
    data = BedrockService().converse_json(prompt)
    req = Requirements.model_validate(data)
    return {"requirements": req.model_dump(), "trace": _trace(state, "Requirements extracted")}


async def search_web(state: ShoppingState) -> ShoppingState:
    results = await ExaService().search(state["query"], state.get("max_results", 5))
    return {"search_results": results, "trace": _trace(state, f"Exa returned {len(results)} results")}


def normalize_products(state: ShoppingState) -> ShoppingState:
    products: list[dict] = []
    for idx, item in enumerate(state.get("search_results", [])):
        highlights = item.get("highlights") or []
        text = item.get("text") or ""
        summary = " ".join(highlights[:3]) if highlights else text[:500]
        product = Product(
            title=item.get("title") or f"Result {idx + 1}",
            url=item.get("url") or "https://example.com",
            summary=summary.strip(),
            source="Exa",
            score=max(0.0, 1.0 - idx * 0.1),
            evidence=highlights[:3],
        )
        products.append(product.model_dump(mode="json"))
    return {"products": products, "trace": _trace(state, "Results normalized")}


def recommend(state: ShoppingState) -> ShoppingState:
    products = state.get("products", [])
    if not products:
        recommendation = "No suitable products were found. Try broadening the request."
    else:
        compact = [
            {"title": p["title"], "summary": p["summary"], "url": p["url"]}
            for p in products[:5]
        ]
        prompt = f"""
You are a careful shopping assistant. The user requested: {state['query']}
Requirements: {state.get('requirements')}
Candidate products: {compact}
Recommend the best candidate, explain tradeoffs, and mention that prices and availability must be verified at checkout.
Do not invent missing specifications or prices. Keep it under 180 words.
"""
        recommendation = BedrockService().converse_text(prompt)
    return {"recommendation": recommendation, "trace": _trace(state, "Recommendation generated")}


def build_graph():
    graph = StateGraph(ShoppingState)
    graph.add_node("parse_requirements", parse_requirements)
    graph.add_node("search_web", search_web)
    graph.add_node("normalize_products", normalize_products)
    graph.add_node("recommend", recommend)
    graph.add_edge(START, "parse_requirements")
    graph.add_edge("parse_requirements", "search_web")
    graph.add_edge("search_web", "normalize_products")
    graph.add_edge("normalize_products", "recommend")
    graph.add_edge("recommend", END)
    return graph.compile()


shopping_graph = build_graph()
