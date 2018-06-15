from langchain.prompts import PromptTemplate
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import json

class EvidenceAnalysisAgent:
    def __init__(self, llm, source_weights: dict = None):
        self.llm = llm
        self.source_weights = source_weights
        self.stance_prompt = PromptTemplate(
            input_variables=["claim", "evidence", "source"],

            template="""
            You are an expert in claim verification and evidence reasoning.
            Your task is to analyze the relationship between a given claim and a piece of evidence.

            For each input, determine:
            1. The stance of the evidence relative to the claim: choose from ["support", "contradict", "neutral"].
            2. A reasoning summary: a short explanation (2–3 sentences) for why you believe this stance applies.
            3. A credibility score (0 to 1): representing how reliable this evidence seems for assessing the claim,
               considering both content quality and source domain.

            Example output format (strictly follow this JSON structure):
            {{
                "stance": "support",
                "reasoning": "The evidence explicitly confirms the claim’s mechanism using peer-reviewed data.",
                "credibility": 0.92
            }}

            Claim:
            {claim}

            Source:
            {source}

            Evidence:
            {evidence}

            JSON output:
            """
        )
        self.vectorizer = TfidfVectorizer()

    def _get_source_weight(self, source_url: str) -> float:
        for key, weight in self.source_weights.items():
            if key in source_url:
                return weight
        return self.source_weights.get("default", 0.7)

    def _get_similarity(self, claim: str, evidence: str) -> float:
        try:
            tfidf_matrix = self.vectorizer.fit_transform([claim, evidence])
            return cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
        except ValueError:
            return 0.0

    def analyze_evidence(self, claim, evidence_list: list[dict]) -> dict:
        analyzed_evidence = []
        total_weighted_score = 0
        total_weight = 0

        for ev in evidence_list:
            prompt_input = {
                "claim": claim,
                "evidence": ev["evidence"],
                "source": ev["source"]
            }

            final_prompt = self.stance_prompt.format(**prompt_input)
            response = self.llm.invoke(final_prompt)

            parsed = json.loads(response.content)

            stance = parsed.get("stance").lower()
            credibility = float(parsed.get("credibility"))
            source_weight = self._get_source_weight(ev["source"])
            similarity = self._get_similarity(claim, ev["evidence"])

            weighted_score = credibility * source_weight * similarity
            total_weighted_score += weighted_score
            total_weight += source_weight


            analyzed_evidence.append({
                "source": ev["source"],
                "stance": stance,
                "reasoning": parsed.get("reasoning", ""),
                "credibility": credibility,
                "source_weight": source_weight,
                "similarity": similarity,
                "weighted_score": weighted_score,
                "content": ev["evidence"]
            })
        final_score = total_weighted_score / total_weight if total_weight else 0

        return {
            "claim_id": "1",
            "claim_text": claim,
            "final_credibility_score": round(final_score,5),
            "analyzed_evidence": analyzed_evidence
        }
