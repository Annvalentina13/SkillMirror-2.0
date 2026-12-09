import io
import re
import zipfile
from pathlib import PurePath
from pypdf import PdfReader
from docx import Document
from app.schemas.intelligence import ResumeResult
from app.services.skill_intelligence import extract_skills, analyze_gap

MAX_BYTES = 5 * 1024 * 1024
MAX_TEXT = 100_000
MAX_PAGES = 20
MAX_ZIP_BYTES = 25 * 1024 * 1024


class ResumeParseError(ValueError):
    pass


def parse_resume(filename: str, data: bytes) -> str:
    if not data or len(data) > MAX_BYTES:
        raise ResumeParseError('Upload a nonempty file of at most 5 MiB.')
    ext = PurePath(filename).suffix.lower()
    try:
        if ext == '.pdf':
            if not data.startswith(b'%PDF-'):
                raise ResumeParseError('Invalid PDF signature.')
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted or len(reader.pages) > MAX_PAGES:
                raise ResumeParseError('Encrypted PDFs or PDFs exceeding 20 pages are unsupported.')
            parts = []
            total = 0
            for page in reader.pages:
                part = page.extract_text() or ''
                total += len(part) + 1
                if total > MAX_TEXT:
                    raise ResumeParseError('Extracted text exceeds the limit.')
                parts.append(part)
            text = '\n'.join(parts)
        elif ext == '.docx':
            with zipfile.ZipFile(io.BytesIO(data)) as archive:
                entries = archive.infolist()
                if len(entries) > 1000 or sum(e.file_size for e in entries) > MAX_ZIP_BYTES:
                    raise ResumeParseError('DOCX archive exceeds safety limits.')
                if 'word/document.xml' not in archive.namelist():
                    raise ResumeParseError('Invalid DOCX document.')
            doc = Document(io.BytesIO(data))
            parts = [p.text for p in doc.paragraphs]
            for table in doc.tables:
                for row in table.rows:
                    parts.extend(cell.text for cell in row.cells)
            text = '\n'.join(parts)
        elif ext == '.txt':
            text = data.decode('utf-8-sig')
        else:
            raise ResumeParseError('Only PDF, DOCX and UTF-8 TXT are supported.')
    except ResumeParseError:
        raise
    except Exception as exc:
        raise ResumeParseError('The document could not be read.') from exc
    text = text.strip()
    if not text or '\x00' in text:
        raise ResumeParseError('No readable text found. Scanned PDFs require OCR, which is not supported.')
    if len(text) > MAX_TEXT:
        raise ResumeParseError('Extracted text exceeds the limit.')
    return text


HEADINGS = {
    'education': r'education|academic background|qualifications',
    'skills': r'skills|technical skills|core competencies|technologies',
    'experience': r'experience|work experience|professional experience|internships|employment',
    'projects': r'projects|academic projects|personal projects|selected projects',
}


def evaluate_resume(text: str, required_skills: list[str] | None = None) -> ResumeResult:
    if not text.strip():
        raise ValueError('Resume text cannot be blank.')
    sections = {name: bool(re.search(r'^\s*(?:' + pattern + r')\s*:?\s*$', text, re.I | re.M)) for name, pattern in HEADINGS.items()}
    sections['contact'] = bool(re.search(r'[\w.+-]+@[\w.-]+\.[A-Za-z]{2,}', text))
    skills = extract_skills(text).skills
    # Experience OR projects counts toward the same student-friendly criterion.
    criteria = [sections['contact'], sections['education'], sections['skills'], sections['experience'] or sections['projects']]
    recs = []
    if not sections['contact']: recs.append('Include a professional contact email.')
    if not sections['education']: recs.append('Add a clearly labelled education section.')
    if not sections['skills']: recs.append('Add a clearly labelled skills section with skills you can demonstrate.')
    if not (sections['experience'] or sections['projects']): recs.append('Describe relevant projects, internships or experience.')
    if not skills: recs.append('Name relevant technical skills explicitly where supported by your work.')
    gap = analyze_gap(skills, required_skills) if required_skills else None
    if gap and gap.missing: recs.append('Consider learning missing target skills; only list them once you can demonstrate them.')
    return ResumeResult(skills=skills, sections=sections, word_count=len(text.split()), completeness_percent=round(100*sum(criteria)/len(criteria),2), recommendations=recs, skill_gap=gap, warnings=['Heuristic section detection and skill mentions only; not an ATS score or proof of proficiency.'])
