from pydantic import BaseModel, Field

class TextInput(BaseModel):
    text: str = Field(min_length=1, max_length=100_000)

class SkillEvidence(BaseModel):
    skill: str
    matched_alias: str
    start: int
    end: int

class ExtractionResult(BaseModel):
    skills: list[str]
    evidence: list[SkillEvidence]
    taxonomy_size: int

class GapInput(BaseModel):
    skills: list[str] = Field(max_length=300)
    required_skills: list[str] = Field(min_length=1, max_length=300)

class GapResult(BaseModel):
    matched: list[str]
    missing: list[str]
    additional: list[str]
    readiness_percent: float
    matched_count: int
    required_count: int

class ResumeResult(BaseModel):
    skills: list[str]
    sections: dict[str, bool]
    word_count: int
    completeness_percent: float
    recommendations: list[str]
    skill_gap: GapResult | None = None
    warnings: list[str] = Field(default_factory=list)
