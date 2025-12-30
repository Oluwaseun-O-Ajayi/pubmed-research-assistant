import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pubmed_research_assistant import PubMedSearch, KeywordExtractor

# Initialize searcher
searcher = PubMedSearch(email="oluwaseun.ajayi@uga.edu")

# Perform a basic search
print("\n🔍 Searching for CRISPR papers...\n")
pmids = searcher.search(
    query="CRISPR Cas9 gene editing",
    max_results=20
)

# Fetch details
articles = searcher.fetch_details(pmids)

# Display summary
print(f"\n📚 Retrieved {len(articles)} papers")
print("\nFirst 3 papers:")
for i, paper in enumerate(articles[:3], 1):
    print(f"\n{i}. {paper['title']}")
    print(f"   Year: {paper['year']}")
    print(f"   Journal: {paper['journal']}")

# Save results
df = searcher.to_dataframe()
df.to_csv("results/crispr_search.csv", index=False)
print("\n✅ Results saved to results/crispr_search.csv")