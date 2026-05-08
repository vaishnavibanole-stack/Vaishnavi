# ============================================================================
# API Configuration
# ============================================================================

MAX_TURNS = 8
MAX_RECOMMENDATIONS = 10
MIN_RECOMMENDATIONS = 1
MIN_CONTEXT_TURNS = 2

# ============================================================================
# SHL Valid URLs
# ============================================================================

VALID_SHL_URLS = [
    "https://www.shl.com/solutions/products/individual-test-solutions/",
    "https://www.shl.com/",
]

# ============================================================================
# Out-of-Scope Keywords
# ============================================================================

OUT_OF_SCOPE_KEYWORDS = [
    "salary",
    "compensation",
    "benefits",
    "pay",
    "wage",
    "legal",
    "compliance",
    "gdpr",
    "discrimination",
    "lawsuit",
    "hiring process",
    "recruitment strategy",
    "headcount",
    "budget",
]

# ============================================================================
# Clarifying Questions
# ============================================================================

CLARIFYING_QUESTIONS = {
    "role": "What role are you hiring for? (e.g., developer, manager, analyst)",
    "seniority": "What seniority level? (e.g., junior, mid, senior)",
    "skills": "What technical skills or focus areas?",
    "type": "Do you need technical assessments, personality assessments, or both?",
}

# ============================================================================
# Role Keywords
# ============================================================================

ROLE_KEYWORDS = {
    "developer": ["developer", "engineer", "programmer", "coder"],
    "manager": ["manager", "lead", "director", "supervisor", "boss"],
    "analyst": ["analyst", "data analyst", "business analyst"],
    "designer": ["designer", "ux", "ui", "product designer"],
    "qa": ["qa", "tester", "quality assurance"],
    "devops": ["devops", "infrastructure", "sre", "operations"],
    "product": ["product manager", "pm", "product"],
    "sales": ["sales", "account executive", "business development"],
    "support": ["support", "customer service", "success"],
}

# ============================================================================
# Seniority Keywords
# ============================================================================

SENIORITY_KEYWORDS = {
    "junior": ["junior", "entry", "graduate", "trainee", "0-2 years", "0-2yrs"],
    "mid": ["mid", "intermediate", "mid-level", "3-5 years", "3-5yrs", "4 years"],
    "senior": ["senior", "5+ years", "10 years", "experienced", "principal"],
    "lead": ["lead", "principal", "staff", "tech lead"],
}

# ============================================================================
# Skill Keywords
# ============================================================================

SKILL_KEYWORDS = {
    "java": ["java"],
    "python": ["python"],
    "c#": ["c#", "csharp", ".net"],
    "javascript": ["javascript", "js", "typescript"],
    "sql": ["sql", "database", "postgres", "mysql"],
    "aws": ["aws", "cloud", "azure", "gcp"],
    "leadership": ["leadership", "people", "team"],
    "communication": ["communication", "stakeholder", "presentation"],
    "problem-solving": ["problem", "solving", "analytical"],
}

# ============================================================================
# Assessment Type Keywords
# ============================================================================

ASSESSMENT_TYPE_KEYWORDS = {
    "knowledge": ["knowledge", "technical", "coding", "programming", "skill"],
    "ability": ["reasoning", "verbal", "numerical", "analytical"],
    "personality": ["personality", "behavior", "culture", "soft", "traits"],
    "work styles": ["work styles", "job fit", "role fit"],
    "motivation": ["motivation", "values", "drivers"],
}
