from fastapi import APIRouter, HTTPException
from app.graph.workflow import shopping_graph
from app.models.schemas import ShoppingRequest, ShoppingResponse

router = APIRouter(prefix="/api/v1", tags=["shopping"])


@router.get("/health")
def health() -> dict:
    return {"status": "ok"}


@router.post("/shop", response_model=ShoppingResponse)
async def shop(request: ShoppingRequest) -> ShoppingResponse:
    try:
        result = await shopping_graph.ainvoke(
            {"query": request.query, "max_results": request.max_results, "trace": []}
        )
        return ShoppingResponse(
            query=request.query,
            requirements=result["requirements"],
            products=result.get("products", []),
            recommendation=result.get("recommendation", ""),
            trace=result.get("trace", []),
        )
    except Exception as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
