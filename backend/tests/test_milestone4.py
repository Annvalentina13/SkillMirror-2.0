import io
import pytest
from docx import Document
from app.services.skill_intelligence import extract_skills, analyze_gap
from app.services.resume_studio import parse_resume, evaluate_resume, ResumeParseError


def test_aliases():
    result = extract_skills('Python, JS, PostgreSQL, postgres, C++, React.js')
    assert set(result.skills) == {'Python','JavaScript','PostgreSQL','C++','React'}


def test_boundaries():
    assert extract_skills('JavaScript and email and HTML5').skills == ['HTML','JavaScript']


def test_offsets():
    text = 'Built with Python and SQL.'
    for item in extract_skills(text).evidence:
        assert text[item.start:item.end] == item.matched_alias


def test_empty_extraction():
    assert extract_skills('hello world').skills == []


def test_gap():
    result = analyze_gap(['python','JS','postgres','Git'], ['Python','JavaScript','Docker','SQL'])
    assert result.readiness_percent == 50
    assert result.missing == ['Docker','SQL']


def test_gap_duplicates_unknown():
    result = analyze_gap(['PYTHON','Python','Custom Tool'], ['python','Python','custom tool'])
    assert result.readiness_percent == 100 and result.required_count == 2


def test_blank_required():
    with pytest.raises(ValueError): analyze_gap([], [' '])


def test_txt():
    assert parse_resume('resume.txt', b'Python') == 'Python'


def test_docx():
    doc = Document(); doc.add_paragraph('Python'); buf = io.BytesIO(); doc.save(buf)
    assert parse_resume('resume.docx', buf.getvalue()) == 'Python'


@pytest.mark.parametrize('name,data', [('x.exe',b'hello'),('x.pdf',b'bad'),('x.docx',b'bad'),('x.txt',b''),('x.txt',b'\xff')])
def test_bad_upload(name,data):
    with pytest.raises(ResumeParseError): parse_resume(name,data)


def test_resume_student():
    result = evaluate_resume('person@example.com\nEducation\nDegree\nSkills\nPython\nProjects\nBuilt an app', ['Python','Docker'])
    assert result.completeness_percent == 100
    assert result.skill_gap.readiness_percent == 50
    assert not result.sections['experience']


def test_resume_missing():
    result = evaluate_resume('Python')
    assert result.completeness_percent == 0
    assert result.recommendations
