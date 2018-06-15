import os
import argparse
import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from agents.input_handler import extract_text
from agents.claim_extractor import ClaimExtractionAgent
from agents.evidence_retriever import ClaimEvidenceRetriever
from agents.evidence_analyzer import EvidenceAnalysisAgent
from agents.claim_updater import update_document
from agents.claim_rewrite import ClaimRewriterAgent
load_dotenv()

with open("config.json", "r") as f:
    config = json.load(f)

llm = ChatOpenAI(model_name=config["llm"]["model_name"], openai_api_key=os.environ.get("OPENAI_API_KEY"))

def main(file_path: str):

    if not os.path.exists("Report"):
        os.makedirs("Report")


    print("\nExtracting text from the document...")
    text = extract_text(file_path)
    print("Text extracted successfully.")

    # 1 - CLAIM EXTRACTING AGENT
    print("\nExtracting claims...")
    claim_extractor = ClaimExtractionAgent(llm)
    claims = claim_extractor.extract_claims(text)
    print(f"Found {len(claims)} claims.")

    # 2 - GET SOURCES FOR CLAIM
    claim_stat = claims[0]['claim_text']
    claim_part, keywords_part = claim_stat.split("Keywords:")
    claim_statement = claim_part.replace("Main claim:", "").strip()
    keywords = [kw.strip() for kw in keywords_part.split(",")]
    print("Claim statement:", claim_statement)
    print("Keywords:", keywords)
    print("\nRetrieving evidence...")
    try:
        evidence_retriever = ClaimEvidenceRetriever()
        evidence = evidence_retriever.retrieve_all(keywords,claim_statement)
        print(f"Found {len(evidence)} pieces of evidence.")
    except ValueError as e:
        print(e)
        print("Skipping evidence retrieval for this claim.")
        evidence = []

    # 3 - ANALYZING SOURCES AGENT
    print("\nAnalyzing evidence...")
    evidence_analyzer = EvidenceAnalysisAgent(llm, source_weights=config["evidence_analyzer"]["source_weights"])
    analysis = evidence_analyzer.analyze_evidence(claim_statement, evidence)

    #4 - UPDATE CLAIM
    print("\nUpdating Claim...")
    claim_updater = ClaimRewriterAgent(llm)
    updated_claim = claim_updater.rewrite_claim(claim_statement, evidence)

    # 5 - UPDATE REPORT
    update_document(text,claim_statement,updated_claim,analysis,f'Report/report_{keywords[0]}.pdf')
    print('\nDocument saved ')

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="Agentic Claim Verification System")
    parser.add_argument("file_path", help="The path to the input file (txt, pdf, docx).")
    args = parser.parse_args()
    main(args.file_path)