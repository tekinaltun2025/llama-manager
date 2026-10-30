from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional

from app.services.studio_manager import studio_manager

router = APIRouter(prefix="/api/studio", tags=["studio"])


class QuantizeRequest(BaseModel):
    model_path: str
    output_name: str
    method: str
    n_threads: Optional[int] = None
    allow_requantize: bool = True
    leave_output_tensor: bool = False
    pure: bool = False
    dry_run: bool = False


class BenchRequest(BaseModel):
    model_path: str
    n_threads: int = 8
    n_prompt: int = 128
    n_gen: int = 128
    n_gpu_layers: int = 99
    repetitions: int = 1


@router.post("/quantize")
async def quantize_model(req: QuantizeRequest):
    try:
        job = studio_manager.start_quantize(
            req.model_path,
            req.output_name,
            req.method,
            n_threads=req.n_threads,
            allow_requantize=req.allow_requantize,
            leave_output_tensor=req.leave_output_tensor,
            pure=req.pure,
            dry_run=req.dry_run,
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return job.to_dict()


@router.post("/bench")
async def benchmark_model(req: BenchRequest):
    try:
        job = studio_manager.start_bench(
            req.model_path,
            n_threads=req.n_threads,
            n_prompt=req.n_prompt,
            n_gen=req.n_gen,
            n_gpu_layers=req.n_gpu_layers,
            repetitions=req.repetitions,
        )
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e))
    return job.to_dict()


@router.get("/jobs")
async def list_jobs():
    return studio_manager.list_jobs()


@router.get("/jobs/{job_id}")
async def get_job(job_id: str, lines: int = 200):
    job = studio_manager.get_job(job_id)
    if not job:
        raise HTTPException(status_code=404, detail="İş bulunamadı")
    data = job.to_dict(include_output=False)
    data["output"] = job.output[-lines:]
    return data


@router.post("/jobs/{job_id}/cancel")
async def cancel_job(job_id: str):
    if not studio_manager.cancel_job(job_id):
        raise HTTPException(status_code=400, detail="İş iptal edilemedi")
    return {"status": "cancelled"}


@router.get("/devices")
async def list_devices():
    return {"lines": await studio_manager.list_devices()}


@router.get("/methods")
async def get_quantization_methods():
    return [
        {"id": "Q2_K", "bpw": 2.6, "note": "en küçük, kalite kaybı yüksek"},
        {"id": "Q3_K_S", "bpw": 3.4, "note": "çok küçük"},
        {"id": "Q3_K_M", "bpw": 3.9, "note": "küçük/dengeli"},
        {"id": "Q3_K_L", "bpw": 4.3, "note": "küçük, daha iyi kalite"},
        {"id": "Q4_0", "bpw": 4.5, "note": "klasik 4-bit"},
        {"id": "Q4_K_S", "bpw": 4.6, "note": "hızlı"},
        {"id": "Q4_K_M", "bpw": 4.9, "note": "önerilen denge"},
        {"id": "Q5_K_S", "bpw": 5.5, "note": "yüksek kalite"},
        {"id": "Q5_K_M", "bpw": 5.7, "note": "çok yüksek kalite"},
        {"id": "Q6_K", "bpw": 6.6, "note": "neredeyse kayıpsız"},
        {"id": "Q8_0", "bpw": 8.5, "note": "arşiv / referans"},
        {"id": "F16", "bpw": 16.0, "note": "yarım duyarlılık"},
    ]
