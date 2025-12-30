import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from pubmed_research_assistant import PubMedSearch, CitationExporter

# Initialize
searcher = PubMedSearch(email="oluwaseun.ajayi@uga.edu")
citation_exporter = CitationExporter()

# Search for papers
print("\n🔍 Searching for AI drug discovery papers...\n")
pmids = searcher.search(
    query="artificial intelligence drug discovery",
    max_results=20
)

articles = searcher.fetch_details(pmids)

# Export in multiple formats
print("\n📄 Exporting citations...\n")

citation_exporter.to_bibtex(
    articles,
    output_file="results/references.bib"
)

citation_exporter.to_apa(
    articles,
    output_file="results/references_apa.txt"
)

print(f"\n✅ Exported {len(articles)} citations in multiple formats!")