import re
from typing import List, Set, Dict

# Canonical skill inventory (expanded with general terms mentioned)
TECHNICAL_SKILLS = {
    'programming': [
        'python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'php', 'ruby',
        'go', 'swift', 'kotlin', 'scala', 'rust', 'r', 'matlab', 'perl'
    ],
    'web_development': [
        'html', 'css', 'react', 'angular', 'vue', 'node.js', 'node', 'express', 'django',
        'flask', 'laravel', 'spring', 'asp.net', 'bootstrap', 'jquery'
    ],
    'databases': [
        'sql', 'mysql', 'postgresql', 'postgres', 'mongodb', 'redis', 'sqlite', 'oracle',
        'sql server', 'cassandra', 'elasticsearch', 'neo4j'
    ],
    'cloud_devops': [
        'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins', 'git', 'github',
        'gitlab', 'terraform', 'ansible', 'chef', 'puppet', 'ci/cd'
    ],
    'data_science': [
        'pandas', 'numpy', 'scikit-learn', 'sklearn', 'tensorflow', 'pytorch', 'keras',
        'matplotlib', 'seaborn', 'plotly', 'tableau', 'power bi', 'excel',
        'spss', 'sas', 'machine learning', 'deep learning', 'nlp', 'analytics', 'data analysis'
    ],
    'general_tools': [
        'jira', 'confluence', 'notion', 'airflow', 'dbt', 'looker', 'databricks', 'spark'
    ]
}

SOFT_SKILLS = [
    'leadership', 'communication', 'teamwork', 'problem solving', 'analytical thinking',
    'creative thinking', 'critical thinking', 'time management', 'project management',
    'organizational skills', 'adaptability', 'flexibility', 'collaboration',
    'negotiation', 'presentation skills', 'customer service', 'sales',
    'marketing', 'strategic planning', 'decision making', 'innovation',
    'attention to detail', 'multitasking', 'conflict resolution',
    'technology', 'mathematics', 'data collection', 'reporting'
]

DOMAIN_SKILLS = {
    'finance': [
        'financial analysis', 'accounting', 'budgeting', 'forecasting', 'investment',
        'risk management', 'financial modeling', 'taxation', 'audit', 'compliance'
    ],
    'marketing': [
        'digital marketing', 'content marketing', 'social media marketing', 'seo',
        'sem', 'ppc', 'email marketing', 'brand management', 'market research',
        'advertising', 'campaign management', 'analytics'
    ],
    'hr': [
        'recruitment', 'talent acquisition', 'employee relations', 'performance management',
        'compensation and benefits', 'training and development', 'hr policies',
        'payroll', 'onboarding', 'employee engagement', 'hr analytics'
    ],
    'operations': [
        'supply chain management', 'logistics', 'inventory management', 'quality assurance',
        'process improvement', 'lean', 'six sigma', 'manufacturing', 'procurement'
    ]
}

_SKILL_SEP = re.compile(r"\s*[•·\-\u2022\u25CF\u25E6\u2219]?\s*")
_HEADER = re.compile(r"\b(key\s+skills?|skills)\b\s*[:\-]?\s*", re.I)
_BULLET_LINE = re.compile(r"^[\s•·\-\*\u2022].+", re.M)


def _extract_key_skills_section(text: str) -> List[str]:
    """Extract bullet-style skills under a 'Key Skills'/'Skills' header if present.
    Prioritized over generic keyword scan.
    """
    s = text.lower()
    m = _HEADER.search(s)
    if not m:
        return []

    start = m.end()
    # Take the next ~12 lines or until a blank line/another section keyword
    tail = s[start:]
    lines = []
    for ln in tail.splitlines()[:20]:
        ln = ln.strip()
        if not ln:
            break
        # Stop if we hit another obvious section header
        if re.match(r"\b(responsibilities|experience|projects|work\s+history|education|summary|objective|about|profile)\b", ln):
            break
        # accept bullet-ish or comma-separated lines
        if _BULLET_LINE.match(ln) or "," in ln or "•" in ln or "·" in ln:
            lines.append(ln)
        else:
            # single word/short lines also okay under skills
            if len(ln.split()) <= 4:
                lines.append(ln)
    # Split collected lines on separators and clean
    raw = re.split(r"[•·\u2022\u25CF\u25E6\u2219,;\|]", " ".join(lines))
    skills = []
    for tok in raw:
        t = tok.strip(" -•·*:\t\n\r").lower()
        if 2 <= len(t) <= 40:
            skills.append(t)
    return list(dict.fromkeys(skills))  # de-dupe preserve order


def _scan_known_inventories(text: str) -> Set[str]:
    s = text.lower()
    found: Set[str] = set()
    for cat in TECHNICAL_SKILLS.values():
        for sk in cat:
            if sk in s:
                found.add(sk)
    for sk in SOFT_SKILLS:
        if sk in s:
            found.add(sk)
    for cat in DOMAIN_SKILLS.values():
        for sk in cat:
            if sk in s:
                found.add(sk)
    return found


def extract_skills(text: str) -> List[str]:
    """Extract skills, prioritizing explicit 'Key Skills' bullets if present."""
    if not text:
        return []

    key_section = _extract_key_skills_section(text)
    inventory_hits = list(_scan_known_inventories(text))

    # Prioritize explicit key-section skills first, then inventory hits not already included
    seen = set()
    result: List[str] = []

    for sk in key_section:
        if sk and sk not in seen:
            seen.add(sk)
            result.append(sk)

    for sk in inventory_hits:
        if sk and sk not in seen:
            seen.add(sk)
            result.append(sk)

    # Small canonicalization for common variants
    canonical_map = {
        'data analysis': 'data analysis',
        'analytics': 'analytics',
        'ms excel': 'excel',
        'excel': 'excel',
        'powerbi': 'power bi',
        'sql server': 'sql server',
    }
    result = [canonical_map.get(sk, sk) for sk in result]

    return result


def highlight_matching_skills(resume_skills: List[str], job_skills: List[str]) -> List[str]:
    """Return intersection with len-based partial matching (unchanged API)."""
    if not resume_skills or not job_skills:
        return []
    resume_set = {s.lower() for s in resume_skills}
    job_set = {s.lower() for s in job_skills}

    exact = resume_set & job_set

    partial = set()
    for r in resume_set:
        for j in job_set:
            if r == j:
                continue
            if r in j or j in r:
                if abs(len(r) - len(j)) <= 3:
                    partial.add(j)
    return list(exact | partial)
