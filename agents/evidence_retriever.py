import os
import requests
import wikipedia
from typing import List, Dict
from dotenv import load_dotenv
load_dotenv()

class ClaimEvidenceRetriever:
    def __init__(self):
        # Load API keys
        self.tavily_key = os.getenv("TAVILY_API_KEY")
        self.google_key = os.getenv("GOOGLE_FACTCHECK_API_KEY")
        try:
            from tavily import TavilyClient
            self.tavily_client = TavilyClient(api_key=self.tavily_key)
        except ImportError:
            self.tavily_client = None
            print("Tavily error")

        wikipedia.set_lang("en")

    # ---------- Tavily ----------
    def _retrieve_tavily(self, claim: str) -> List[Dict]:
        results = []
        if not self.tavily_client:
            return results
        try:
            print(f"[Tavily] Searching for: {claim}")
            resp = self.tavily_client.search(query=claim, search_depth="advanced")
            for r in resp.get("results", []):
                results.append({
                    "claim": claim,
                    "evidence": r.get("content", ""),
                    "source": r.get("url", "")
                })
        except Exception as e:
            print(f"[Tavily Error] {e}")
        return results

    # ---------- Wikipedia ----------
    def _retrieve_wikipedia(self, keyword: str) -> List[Dict]:
        results = []
        try:
            print(f"[Wikipedia] Searching for: {keyword}")
            titles = wikipedia.search(keyword, results=3)
            for t in titles:
                try:
                    page = wikipedia.page(t, auto_suggest=False)
                    results.append({
                        "claim": keyword,
                        "evidence": page.summary[:800],
                        "source": page.url
                    })
                except Exception:
                    continue
        except Exception as e:
            print(f"[Wikipedia Error] {e}")
        return results

    def _retrieve_google_factcheck(self, keyword: str) -> List[Dict]:
        results = []
        if not self.google_key:
            return results
        endpoint = "https://factchecktools.googleapis.com/v1alpha1/claims:search"
        params = {"query": keyword, "key": self.google_key}
        try:
            print(f"[Google Fact Check] Searching for: {keyword}")
            resp = requests.get(endpoint, params=params)
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get("claims", []):
                    review = item.get("claimReview", [{}])[0]
                    results.append({
                        "claim": keyword,
                        "evidence": f"{item.get('text', '')} | Rating: {review.get('textualRating', 'N/A')} | {review.get('title', '')}",
                        "source": review.get("url", "")
                    })
            else:
                print(f"[Google Fact Check Error {resp.status_code}] {resp.text}")
        except Exception as e:
            print(f"[Google Fact Check Exception] {e}")
        return results

    def retrieve_all(self, keywords: List[str], claim_text: str) -> List[Dict]:
        print('keywords: ',keywords)
        print('claim_text: ',claim_text)

        all_evidence = []
        all_evidence.extend(self._retrieve_tavily(claim_text))

        for kw in keywords:
            all_evidence.extend(self._retrieve_wikipedia(kw))
            all_evidence.extend(self._retrieve_google_factcheck(kw))

        return all_evidence
