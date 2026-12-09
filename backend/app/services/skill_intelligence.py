import re
import unicodedata
from functools import lru_cache
from app.data.skill_taxonomy import SKILL_ALIASES
from app.schemas.intelligence import ExtractionResult, SkillEvidence, GapResult


def normalize(value: str) -> str:
    return ' '.join(unicodedata.normalize('NFKC', value).casefold().split())


ALIASES = {normalize(a): skill for skill, aliases in SKILL_ALIASES.items() for a in (*aliases, skill)}


def canonicalize(value: str) -> str:
    key = normalize(value)
    return ALIASES.get(key, key)


@lru_cache(maxsize=1)
def _pattern():
    # Avoid single-letter ambiguous matches, and prefer longer aliases.
    terms = sorted((a for a in ALIASES if len(a) > 1), key=lambda a: (-len(a), a))
    return re.compile(r'(?<![\w+#])(?:' + '|'.join(re.escape(a).replace(r'\ ', r'\s+') for a in terms) + r')(?![\w+#])', re.IGNORECASE)


def extract_skills(text: str) -> ExtractionResult:
    # Evidence offsets refer to the original text, not a normalized copy.
    evidence = []
    seen = set()
    for match in _pattern().finditer(text):
        skill = ALIASES.get(normalize(match.group()))
        if skill and skill not in seen:
            seen.add(skill)
            evidence.append(SkillEvidence(skill=skill, matched_alias=match.group(), start=match.start(), end=match.end()))
    return ExtractionResult(skills=sorted(seen, key=str.casefold), evidence=evidence, taxonomy_size=len(SKILL_ALIASES))


def analyze_gap(skills: list[str], required_skills: list[str]) -> GapResult:
    def unique(values):
        return {canonicalize(v): ALIASES.get(normalize(v), v.strip()) for v in values if v.strip()}
    actual, required = unique(skills), unique(required_skills)
    if not required:
        raise ValueError('At least one nonblank required skill is needed.')
    matched = actual.keys() & required.keys()
    missing = required.keys() - actual.keys()
    additional = actual.keys() - required.keys()
    return GapResult(matched=sorted((required[k] for k in matched), key=str.casefold),
                     missing=sorted((required[k] for k in missing), key=str.casefold),
                     additional=sorted((actual[k] for k in additional), key=str.casefold),
                     readiness_percent=round(100 * len(matched) / len(required), 2),
                     matched_count=len(matched), required_count=len(required))
