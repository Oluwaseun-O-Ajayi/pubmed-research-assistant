import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pubmed_research_assistant import PubMedSearch, PublicationTrendAnalyzer

# Initialize
searcher = PubMedSearch(email="oluwaseun.ajayi@uga.edu")
trend_analyzer = PublicationTrendAnalyzer()

# Search for papers
print("\n🔍 Searching for mRNA vaccine papers...\n")
pmids = searcher.search(
    query="mRNA vaccine",
    max_results=200
)

articles = searcher.fetch_details(pmids)

# Analyze trends
print("\n📊 Analyzing publication trends...\n")
trends = trend_analyzer.analyze_trends(articles)
print(trends)

# Plot trends
trend_analyzer.plot_trends(
    trends,
    save_path="results/mrna_trends.png"
)

print("\n✅ Trend analysis complete!")