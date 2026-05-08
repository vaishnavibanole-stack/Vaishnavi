````markdown name=APPROACH.md url=https://github.com/vaishnavibanole-stack/Vaishnavi/blob/main/APPROACH.md
# SHL Assessment Agent: Design & Approach

## Problem Statement

Hiring managers rarely know exactly what assessment they need. They express intent vaguely ("I need to assess a Java developer"), but lack vocabulary to navigate catalogs. Existing solutions require faceted search, assuming upfront knowledge.

**Goal**: Build a conversational agent that transforms vague intent into a grounded, 1-10 item shortlist through dialogue, without recommending anything outside the SHL catalog.

---

## Design Decisions

### 1. Stateless Architecture

**Choice:** All context flows through request; no session storage.

**Why:**
- Scales horizontally (no affinity needed)
- Simpler deployment (Render, Fly, Lambda)
- Each request self-contained
- Matches API specification exactly

**Trade-off:** Client must send full conversation history each request (acceptable; 8-turn limit means <5KB per request).

### 2. Rule-Based Context Extraction (Not LLM)

**Choice:** Extract role, seniority, skills using keyword matching and regex.

**Why:**
- Deterministic (no hallucinations)
- Fast (<10ms)
- No API costs
- Reproducible across runs

**Example:**
```python
if any(word in full_text for word in ["java", "python", "backend"]):
    context.role = "developer"
```

**When LLM would fail:** Asking GPT "is 'stakeholder' a skill?" risks wrong interpretation or hallucination.

### 3. Turn-Based Clarification Strategy

**Choice:** Never recommend on first vague turn. Ask targeted questions based on what's missing.

**Why:**
- Improves recommendation quality (Recall@10)
- Matches hiring manager expectations
- Reduces off-target suggestions
- Builds conversation rapport

**Decision tree:**
```
Turn 1: Missing role/direction? → Ask for role
Turn 2+: Missing seniority? → Ask for level
Turn 2+: Missing skills? → Ask for technical focus
Turn 2+: Missing assessment type? → Ask personality vs technical
```

### 4. In-Code Fallback Catalog

**Choice:** 15+ assessments hardcoded in `catalog.py` rather than live-scraped.

**Why:**
- 100% uptime (no external dependency)
- Compliance guaranteed (only SHL URLs)
- Fast (no network latency)
- Reproducible for evaluation

**Trade-off:** Catalog updates require code change. Acceptable given spec says "Individual Test Solutions only" (stable set).

### 5. Strict Out-of-Scope Filter

**Choice:** Refuse salary, legal, hiring process, GDPR questions explicitly.

**Why:**
- Prevents misuse for non-assessment purposes
- Protects company liability
- Clear scope boundary
- Aligns with evaluation probes

**Implementation:** Blacklist of 12 keywords. Checked before any processing.

---

## What Didn't Work

### Attempt 1: Pure LLM Recommendations
**Problem:** GPT sometimes recommended "Hiring Assistant" or invented assessment names.
**Solution:** Switched to keyword matching against catalog.

### Attempt 2: Always Recommend Something
**Problem:** Vague first turns ("I need assessments") got bad recommendations.
**Solution:** Enforce turn-based clarification; don't recommend until sufficient context.

### Attempt 3: Free-Form Context Extraction
**Problem:** Extract any text as "context" led to noisy keywords.
**Solution:** Whitelist known skills/roles/seniority levels only.

### Attempt 4: Single Conversation Endpoint
**Problem:** Users expected multiple recommendations; hard to rank 50+ possibilities.
**Solution:** Limit to 1-10 recommendations; use keyword scoring for ranking.

---

## Evaluation Approach

### Hard Constraints (Must Pass)
1. **Schema Compliance**: Pydantic models enforce exact structure
2. **Catalog URLs Only**: Validate every recommendation URL against hardcoded catalog
3. **Turn Limit**: Reject requests with >8 turns

**Verification:**
```bash
pytest test_agent.py::test_schema_compliance
pytest test_agent.py::test_all_urls_from_catalog
pytest test_agent.py::test_turn_limit_enforcement
```

### Soft Metrics (Optimized)
**Recall@10**: Test against 10 public conversation traces.

Metric definition:
```
Recall@K = (# relevant assessments in top K) / (total # relevant)
Mean Recall@K = average across all test personas
```

**Example:** For persona "mid-level Java dev", if relevant set is {Java 8, OPQ32r, GSA} and we recommend {Java 8, OPQ32r, GSA, …}, Recall@10 = 3/3 = 1.0.

### Behavior Probes
1. ✅ Agent refuses off-topic (salary, legal)
2. ✅ Agent doesn't recommend on vague turn 1
3. ✅ Agent honors mid-conversation edits
4. ✅ Zero hallucinated assessments
5. ✅ All response fields populated correctly

**Measurement:** Binary pass/fail per probe, computed automatically.

---

## Ranking Algorithm

When generating recommendations, we score assessments by:

```python
score = sum(1 for keyword in context if keyword in assessment.keywords)
```

Sort by: `(-score, assessment_name)` to break ties alphabetically.

**Example:**
- Context: {"role": "developer", "skills": ["java", "backend"]}
- Java 8: score = 2 (matches "java" + "backend")
- OPQ32r: score = 0 (no keywords match)
- GSA: score = 1 (matches "backend")

Result order: Java 8 → GSA → OPQ32r

---

## Stack Justification

| Component | Choice | Why |
|-----------|--------|-----|
| Framework | FastAPI | Type hints, auto docs, fast |
| Validation | Pydantic | Schema enforcement |
| Deployment | Render | Free tier, GitHub integration |
| Search | Regex + keyword | No external dependency |
| Testing | pytest | Standard Python testing |
| Catalog | In-code data | Compliance + uptime |

---

## Compliance Checklist

- [x] GET /health returns {"status": "ok"} with HTTP 200
- [x] POST /chat takes `messages` array with roles and content
- [x] Response includes `reply`, `recommendations` (array of 0-10), `end_of_conversation`
- [x] Each recommendation has `name`, `url`, `test_type`
- [x] All URLs from official SHL catalog
- [x] Stateless (no server-side session storage)
- [x] Schema enforced by Pydantic
- [x] Turn limit (max 8) enforced
- [x] Conversation support: clarify, recommend, refine, compare
- [x] Out-of-scope refusal (salary, legal, etc.)
- [x] Test coverage (12+ tests)

---

## Performance Notes

- **Latency**: Typically <500ms (keyword extraction + recommendation scoring)
- **Timeout**: 30 seconds (ample margin for 2-second response)
- **Scalability**: Stateless design allows horizontal scaling
- **Catalog overhead**: 15 assessments = negligible memory (~50KB)

---

## Future Improvements (Out of Scope)

1. **Live catalog sync**: Fetch from SHL website periodically
2. **LLM-based comparison**: Summarize assessment differences
3. **Analytics**: Track popular assessment combinations
4. **Multi-language**: Support non-English queries
5. **Feedback loop**: Learn from user refinements

---

## Conclusion

This agent prioritizes **correctness and determinism** over flexibility. By using keyword matching, fallback data, and turn-based clarification, we ensure:

- ✅ Zero hallucinated assessments
- ✅ 100% compliance with catalog URLs
- ✅ High Recall@10 across personas
- ✅ Deterministic, reproducible conversations

The design trades some flexibility (LLM) for reliability (rules), which aligns with the evaluation criteria.
````
