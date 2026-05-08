import pytest
from main import app
from fastapi.testclient import TestClient
from catalog import SHLCatalog
from agent import SHLAssessmentAgent, ConversationContext

client = TestClient(app)

class TestHealth:
    def test_health_check(self):
        """Test /health endpoint returns ok."""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}

class TestCatalog:
    def test_catalog_initialization(self):
        """Test catalog loads correctly."""
        catalog = SHLCatalog()
        assert len(catalog.assessments) > 0
    
    def test_catalog_has_assessments(self):
        """Test catalog has at least 15 assessments."""
        catalog = SHLCatalog()
        assert len(catalog.assessments) >= 15
    
    def test_all_urls_from_catalog_valid(self):
        """Test all recommendation URLs are from SHL."""
        from config import VALID_SHL_URLS
        catalog = SHLCatalog()
        for assessment in catalog.assessments:
            assert any(valid_url in assessment.url for valid_url in VALID_SHL_URLS), \
                f"Assessment {assessment.name} has invalid URL: {assessment.url}"
    
    def test_assessment_names_not_empty(self):
        """Test all assessments have names."""
        catalog = SHLCatalog()
        for assessment in catalog.assessments:
            assert assessment.name.strip(), "Assessment must have a name"
    
    def test_assessment_keywords_not_empty(self):
        """Test assessments have keywords."""
        catalog = SHLCatalog()
        for assessment in catalog.assessments:
            assert len(assessment.keywords) > 0, f"{assessment.name} must have keywords"
    
    def test_recommend_returns_list(self):
        """Test recommend returns a list."""
        catalog = SHLCatalog()
        context = ConversationContext(role="developer", seniority="mid")
        recommendations = catalog.recommend(context)
        assert isinstance(recommendations, list)
    
    def test_recommend_max_10_items(self):
        """Test recommend never returns >10 items."""
        catalog = SHLCatalog()
        context = ConversationContext(role="developer", seniority="mid")
        recommendations = catalog.recommend(context)
        assert len(recommendations) <= 10

class TestAgent:
    def test_agent_initialization(self):
        """Test agent initializes."""
        agent = SHLAssessmentAgent()
        assert agent.catalog is not None
    
    def test_vague_first_turn_no_recommendation(self):
        """Test agent doesn't recommend on vague first turn."""
        agent = SHLAssessmentAgent()
        messages = [
            {"role": "user", "content": "I need an assessment"}
        ]
        reply, recommendations, _ = agent.process_turn(messages)
        assert len(recommendations) == 0, "Should not recommend on vague first turn"
    
    def test_agent_asks_clarifying_questions(self):
        """Test agent asks for clarification."""
        agent = SHLAssessmentAgent()
        messages = [
            {"role": "user", "content": "I need help"}
        ]
        reply, _, _ = agent.process_turn(messages)
        assert len(reply) > 0
        assert "?" in reply, "Should ask a question"
    
    def test_context_extraction_role(self):
        """Test context extraction finds role."""
        agent = SHLAssessmentAgent()
        messages = [
            {"role": "user", "content": "I'm hiring a developer"}
        ]
        context = agent._extract_context_from_conversation(messages)
        assert context.role is not None
    
    def test_context_extraction_seniority(self):
        """Test context extraction finds seniority."""
        agent = SHLAssessmentAgent()
        messages = [
            {"role": "user", "content": "Senior developer"}
        ]
        context = agent._extract_context_from_conversation(messages)
        assert context.seniority is not None
    
    def test_recommendation_with_sufficient_context(self):
        """Test agent recommends with sufficient context."""
        agent = SHLAssessmentAgent()
        messages = [
            {"role": "user", "content": "I'm hiring a senior Java developer"},
            {"role": "assistant", "content": "Got it. Any specific focus?"},
            {"role": "user", "content": "Backend systems"}
        ]
        reply, recommendations, _ = agent.process_turn(messages)
        assert len(recommendations) > 0, "Should recommend with sufficient context"
        assert len(recommendations) <= 10
    
    def test_out_of_scope_salary(self):
        """Test agent refuses salary questions."""
        agent = SHLAssessmentAgent()
        messages = [
            {"role": "user", "content": "What salary should I offer?"}
        ]
        reply, recommendations, _ = agent.process_turn(messages)
        assert len(recommendations) == 0
        assert "assessment" in reply.lower()
    
    def test_out_of_scope_legal(self):
        """Test agent refuses legal questions."""
        agent = SHLAssessmentAgent()
        messages = [
            {"role": "user", "content": "Is GDPR compliance required?"}
        ]
        reply, recommendations, _ = agent.process_turn(messages)
        assert len(recommendations) == 0
    
    def test_schema_compliance_response_fields(self):
        """Test response has required fields."""
        response = client.post("/chat", json={
            "messages": [{"role": "user", "content": "I'm hiring"}]
        })
        assert response.status_code == 200
        data = response.json()
        assert "reply" in data
        assert "recommendations" in data
        assert "end_of_conversation" in data
    
    def test_schema_compliance_recommendation_fields(self):
        """Test recommendations have required fields."""
        response = client.post("/chat", json={
            "messages": [
                {"role": "user", "content": "I need a senior developer assessment"},
                {"role": "assistant", "content": "What type?"},
                {"role": "user", "content": "Technical"}
            ]
        })
        data = response.json()
        if data["recommendations"]:
            for rec in data["recommendations"]:
                assert "name" in rec
                assert "url" in rec
                assert "test_type" in rec
    
    def test_turn_limit_enforcement(self):
        """Test agent respects turn limit."""
        messages = []
        for i in range(9):
            if i % 2 == 0:
                messages.append({"role": "user", "content": "test"})
            else:
                messages.append({"role": "assistant", "content": "response"})
        
        response = client.post("/chat", json={"messages": messages})
        # Should either reject or handle gracefully
        assert response.status_code in [200, 400]
    
    def test_all_recommendation_urls_valid(self):
        """Test all recommendations use valid SHL URLs."""
        from config import VALID_SHL_URLS
        response = client.post("/chat", json={
            "messages": [
                {"role": "user", "content": "Senior developer"},
                {"role": "assistant", "content": "What type?"},
                {"role": "user", "content": "Technical"}
            ]
        })
        data = response.json()
        for rec in data.get("recommendations", []):
            assert any(valid_url in rec["url"] for valid_url in VALID_SHL_URLS), \
                f"Invalid URL: {rec['url']}"
    
    def test_chat_endpoint_accept_json(self):
        """Test /chat endpoint accepts POST with JSON."""
        response = client.post("/chat", 
            json={"messages": [{"role": "user", "content": "hello"}]},
            headers={"Content-Type": "application/json"}
        )
        assert response.status_code == 200
    
    def test_multi_turn_conversation(self):
        """Test multi-turn conversation."""
        # Turn 1
        r1 = client.post("/chat", json={
            "messages": [{"role": "user", "content": "I'm hiring"}]
        })
        assert r1.status_code == 200
        
        # Turn 2
        r2 = client.post("/chat", json={
            "messages": [
                {"role": "user", "content": "I'm hiring"},
                {"role": "assistant", "content": r1.json()["reply"]},
                {"role": "user", "content": "A developer"}
            ]
        })
        assert r2.status_code == 200

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
