from langchain.prompts import PromptTemplate

class ClaimExtractionAgent:
    def __init__(self, llm):
        self.llm = llm
        self.prompt = PromptTemplate(
            input_variables=["text"],
            template="""
            You are an expert in claim analysis. 
            Your task is to read the given text and identify the *main claim* — 
            the single most important factual assertion that the text is trying to argue, promote, or prove.

            After identifying the main claim, extract the most relevant *searchable keywords* from that claim.
            These keywords should help in verifying the claim through web or literature searches.

            Guidelines:
            - The main claim is the central factual statement the author wants the reader to believe.
            - Ignore background info, examples, or evidence.
            - Express the claim as a single complete sentence.

            For keyword extraction:
            - Include only *nouns and proper nouns* that represent entities, concepts, or topics (e.g., product names, medical conditions, organizations, chemicals, people, or technologies).
            - Exclude adjectives, numbers, timeframes, verbs, or qualitative terms (e.g., “21 days,” “complete cure,” “effective,” “sustained remission”).
            - Keep the list concise (2–3 keywords).
            - Format output in plain text.

            Example:
            Text: "Dermacure-X is a new medicine that, according to trials, can completely cure finger psoriasis within 21 days of consistent use."
            Output:
            Main claim: Dermacure-X can completely cure finger psoriasis.
            Keywords: Dermacure-X, finger psoriasis, psoriasis

            Now analyze the following text and extract the *main claim* and its *searchable keywords*:
            {text}

            Here are the results:
            """
        )
        self.chain = self.prompt | self.llm

    def extract_claims(self, text: str) -> list[dict]:

        response = self.chain.invoke({"text": text})
        claims = []
        if hasattr(response, 'content') and response.content:
            claims.append({"claim_id": 1, "claim_text": response.content.strip()})

        return claims
