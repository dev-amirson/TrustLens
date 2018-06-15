from langchain.prompts import PromptTemplate


class ClaimRewriterAgent:
    def __init__(self, llm):

        self.llm = llm
        self.prompt = PromptTemplate(
            input_variables=["claim_text", "evidence_list"],
            template="""
            You are a professional fact-checking and rewriting assistant.

            Your task:
            Given an original claim and a list of evidence from reliable sources,
            rewrite the claim into a short, clear, and evidence-grounded paragraph.

            Instructions:
            1. Evaluate whether the evidence supports, refutes, or partially supports the claim.
            2. Rewrite the claim so it aligns with what the evidence actually suggests.
            3. Maintain an objective, factual tone — no exaggeration.
            4. Use simple language and keep it concise (4–6 lines max).
            5. If evidence contradicts the claim, clearly indicate uncertainty or correction.

            Example:
            Original Claim:
            "Dermacure-X can completely cure finger psoriasis within 21 days of consistent use."

            Evidence:
            1. "No known treatment can completely cure psoriasis; most help control symptoms."
            2. "Dermacure-X shows improvement in mild psoriasis cases but not complete remission."

            Rewritten Claim:
            "While Dermacure-X has shown promise in improving mild cases of finger psoriasis, 
            current research indicates that it does not completely cure the condition. 
            Psoriasis remains a chronic disease that can only be managed through ongoing treatment."

            ---
            Original Claim:
            {claim_text}

            Relevant Evidence:
            {evidence_list}

            Now write an evidence-informed, factually accurate version of the claim as a short paragraph:
            """
        )
        self.chain = self.prompt | self.llm

    def rewrite_claim(self, claim_text: str, evidence_list: list[dict]) -> str:

        formatted_evidence = ""
        for idx, ev in enumerate(evidence_list, 1):
            formatted_evidence += f"{idx}. {ev['evidence']} (Source: {ev['source']})\n"

        response = self.chain.invoke({
            "claim_text": claim_text,
            "evidence_list": formatted_evidence
        })

        if hasattr(response, 'content') and response.content:
            return response.content.strip()
        else:
            return "No rewritten claim generated."

