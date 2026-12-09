from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from starlette.concurrency import run_in_threadpool
from app.api.dependencies import CurrentUser
from app.schemas.intelligence import TextInput, ExtractionResult, GapInput, GapResult, ResumeResult
from app.services.skill_intelligence import extract_skills, analyze_gap
from app.services.resume_studio import MAX_BYTES, ResumeParseError, parse_resume, evaluate_resume

router = APIRouter(tags=['Skill Intelligence', 'Resume Studio'])

@router.post('/skills/extract', response_model=ExtractionResult)
def extract(payload: TextInput, user: CurrentUser):
    return extract_skills(payload.text)

@router.post('/skills/gap', response_model=GapResult)
def gap(payload: GapInput, user: CurrentUser):
    try:
        return analyze_gap(payload.skills, payload.required_skills)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post('/resumes/evaluate', response_model=ResumeResult)
def evaluate(payload: TextInput, user: CurrentUser):
    try:
        return evaluate_resume(payload.text)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

@router.post('/resumes/upload', response_model=ResumeResult)
async def upload(user: CurrentUser, file: UploadFile = File(...), target_skills: str = Form(default='', max_length=5000)):
    try:
        data = await file.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise HTTPException(status_code=413, detail='File exceeds 5 MiB.')
        required = [s.strip() for s in target_skills.split(',') if s.strip()]
        if len(required) > 300:
            raise HTTPException(status_code=422, detail='Too many target skills.')
        text = await run_in_threadpool(parse_resume, file.filename or '', data)
        return await run_in_threadpool(evaluate_resume, text, required)
    except ResumeParseError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    finally:
        await file.close()
