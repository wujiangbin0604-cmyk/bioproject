"""Read-only, aggregate artifact API for the separate SRG-FS research extension."""
from __future__ import annotations

import json
from pathlib import Path

from fastapi import APIRouter, HTTPException, Query, Request

router = APIRouter(prefix="/api/v1/robustness", tags=["Feature robustness"])
ARTIFACT = Path("research_extensions/stable_robust_fs/results/formal/dashboard.json")


@router.get("/results")
def research_results(request: Request, k: int | None = Query(None),
                     method: str | None = Query(None), seed: int | None = Query(None),
                     fold: int | None = Query(None)):
    if k is not None and k not in (10, 20, 50, 100):
        raise HTTPException(422, "K 必须为 10、20、50 或 100。")
    if method is not None and method not in ("B0", "B1", "B2", "B3", "B4"):
        raise HTTPException(422, "未知的特征选择方案。")
    root = Path(request.app.state.robustness_root)
    path = root / ARTIFACT
    source = ARTIFACT.as_posix()
    if not path.is_file():
        return {"status": "unavailable", "source": source,
                "message": "正式实验工件尚未就绪，请先执行独立研究实验。不会生成演示指标。", "data": {}}
    if path.stat().st_size > 80 * 1024 * 1024:
        raise HTTPException(503, "研究工件超过读取限制。")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as exc:
        raise HTTPException(503, "研究工件格式无效，请检查实验导出。") from exc
    if not isinstance(data, dict):
        raise HTTPException(503, "研究工件必须为对象。")
    # Expose only a fixed aggregate schema; never raw matrices or prediction IDs.
    allowed = {"status", "protocol", "methods", "summary", "folds", "robustness", "features", "correlation"}
    data = {key: value for key, value in data.items() if key in allowed}
    for key in ("summary", "folds", "robustness", "features"):
        rows = data.get(key, [])
        if not isinstance(rows, list):
            raise HTTPException(503, f"研究工件字段 {key} 格式无效。")
        data[key] = [row for row in rows if isinstance(row, dict) and
                     all(value is None or str(row.get(field)) == str(value)
                         for field, value in (("k", k), ("method", method), ("seed", seed), ("fold", fold))
                         if not (field in ("seed", "fold") and field not in row))]
    # A dashboard alone is insufficient evidence that all planned experiments finished.
    try:
        completion = json.loads((path.parent / "completion.json").read_text(encoding="utf-8"))
        verification = json.loads((path.parent / "verification.json").read_text(encoding="utf-8"))
        complete = (data.get("status") == "complete" and completion.get("status") == "complete"
                    and completion.get("models_fitted") == 300 and completion.get("metrics") == 3900
                    and completion.get("reserved_excluded") == 161 and verification.get("status") == "PASS"
                    and verification.get("independently_recomputed_metric_rows") == 3900)
    except (OSError, ValueError, AttributeError):
        complete = False
    return {"status": "available" if complete else "partial",
            "source": source, "message": "离线实验结果查看；此接口不执行现场训练或推理。", "data": data}


@router.get("/correlation")
def selected_correlation(request: Request, k: int = Query(50), method: str = Query("B3"),
                         seed: int = Query(42), fold: int = Query(0)):
    if k not in (10, 20, 50, 100) or method not in ("B0", "B1", "B2", "B3", "B4") or seed not in (42, 137, 2026) or fold not in range(5):
        raise HTTPException(422, "未知实验条件。")
    root = Path(request.app.state.robustness_root)
    path = root / ARTIFACT.parent / "checkpoints" / f"{seed}_{fold}_{method}.npz"
    if not path.is_file():
        return {"status": "unavailable", "source": "训练折候选池相关性工件", "message": "该划分工件尚未就绪。", "data": {}}
    import numpy as np
    try:
        with np.load(path, allow_pickle=False) as artifact:
            order = artifact["order"][:k]
            matrix = artifact["correlation"]
            if matrix.shape[0] > 500 or matrix.shape[0] != matrix.shape[1] or len(order) != k:
                raise ValueError("Invalid matrix dimensions")
            correlation = matrix[np.ix_(order, order)]
            labels = [f"gene_{int(j)}" for j in artifact["candidate"][order]]
            if not np.isfinite(correlation).all():
                raise ValueError("Nonfinite correlations")
    except (OSError, ValueError, KeyError, IndexError) as exc:
        raise HTTPException(503, "训练侧相关性工件格式无效。") from exc
    return {"status": "available", "source": str(path.relative_to(root)).replace("\\", "/"), "data":
            {"method": method, "k": k, "seed": seed, "fold": fold, "labels": labels, "matrix": correlation.tolist()}}
