# PubMed Research Assistant 📚🔬

A comprehensive Python toolkit for automated literature mining and analysis using the PubMed/NCBI E-utilities API. Designed for researchers, students, and anyone conducting systematic literature reviews.

[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## 🎯 Overview

This toolkit automates tedious literature review tasks, enabling researchers to efficiently search, analyze, and organize scientific publications from PubMed's vast database of biomedical literature.

## 🚀 Key Features

- **Automated PubMed Searches** - Query PubMed programmatically with flexible search terms
- **Metadata Extraction** - Retrieve titles, authors, abstracts, journals, and citations
- **Keyword Analysis** - Extract and visualize top topics from abstracts
- **Publication Trends** - Analyze research activity over time
- **Citation Export** - Generate bibliographies in BibTeX, APA formats
- **Author Networks** - Identify prolific authors and collaboration patterns
- **Batch Processing** - Analyze hundreds of papers in minutes

## ⚡ Quick Start

### Installation

```bash
# Clone the repository
git clone https://github.com/Oluwaseun-O-Ajayi/pubmed-research-assistant.git
cd pubmed-research-assistant

# Install dependencies
pip install -r requirements.txt
```

### Basic Usage

```python
from pubmed_research_assistant import PubMedResearchPipeline

# Initialize pipeline
pipeline = PubMedResearchPipeline(
    email='oluwaseun.ajayi@uga.edu',  # Required by NCBI
    output_dir='results'
)

# Analyze a topic - runs complete analysis automatically
articles = pipeline.analyze_topic(
    query='CRISPR gene editing',
    max_results=100,
    project_name='crispr_review'
)
```

This single command will:
- Search PubMed for relevant articles
- Extract keywords and trends
- Generate citation files
- Create visualizations
- Export all results

## 📋 Requirements

```
requests>=2.28.0
pandas>=1.5.0
matplotlib>=3.6.0
seaborn>=0.12.0
```

**Note:** No API key required! The NCBI E-utilities API is free for non-commercial use.

## 💻 Available Modules

### 1. PubMedSearch

Search and retrieve articles from PubMed.

**Basic Search:**
```python
from pubmed_research_assistant import PubMedSearch

searcher = PubMedSearch(email='oluwaseun.ajayi@uga.edu')

# Search for articles
pmids = searcher.search(
    query='cancer immunotherapy',
    max_results=50
)

# Fetch article details
articles = searcher.fetch_details(pmids)

# Convert to DataFrame
df = searcher.to_dataframe()
df.to_csv('articles.csv', index=False)
```

**Advanced Search Queries:**
```python
# Search in specific fields
"diabetes[Title] AND treatment[Abstract]"

# Date range
"COVID-19[Title] AND (2020[PDAT] : 2023[PDAT])"

# Author search
"Smith J[Author] AND cancer[Title]"

# Journal search
"Nature[Journal] AND CRISPR[Title]"

# Multiple terms
"(machine learning OR artificial intelligence) AND drug discovery"
```

**Output:** List of article dictionaries with:
- PMID, Title, Abstract
- Authors, Journal, Year
- DOI

### 2. KeywordExtractor

Extract and visualize key topics from abstracts.

```python
from pubmed_research_assistant import KeywordExtractor

extractor = KeywordExtractor()

# Extract from single text
keywords = extractor.extract_keywords(abstract_text, top_n=20)

# Extract from multiple articles
all_keywords = extractor.extract_from_articles(articles, top_n=30)

# Visualize
extractor.plot_keyword_cloud(
    all_keywords,
    save_path='results/keywords.png'
)
```

**Features:**
- Automatic stop word removal
- Frequency-based ranking
- Bar chart visualization

### 3. PublicationTrendAnalyzer

Analyze research trends over time.

```python
from pubmed_research_assistant import PublicationTrendAnalyzer

analyzer = PublicationTrendAnalyzer()

# Analyze publication trends
trends = analyzer.analyze_trends(
    articles,
    start_year=2010,
    end_year=2024
)

# Visualize trends
analyzer.plot_trends(
    trends,
    save_path='results/publication_trends.png'
)
```

**Output:**
- Publications per year
- Total and average statistics
- Line plot with area fill

### 4. CitationExporter

Export citations in multiple formats.

**BibTeX Export:**
```python
from pubmed_research_assistant import CitationExporter

exporter = CitationExporter()

# Export as BibTeX
bibtex = exporter.to_bibtex(
    articles,
    output_file='results/references.bib'
)
```

**APA Export:**
```python
# Export as APA format
apa = exporter.to_apa(
    articles,
    output_file='results/references_apa.txt'
)
```

**Supported Formats:**
- BibTeX (.bib) - For LaTeX documents
- APA - American Psychological Association style

### 5. AuthorNetworkAnalyzer

Analyze author collaboration patterns.

```python
from pubmed_research_assistant import AuthorNetworkAnalyzer

network = AuthorNetworkAnalyzer()

# Build collaboration network
network.build_network(articles)

# Find top collaborators for an author
collabs = network.get_top_collaborators('Smith J', top_n=10)

# Find most prolific authors
top_authors = network.get_most_prolific_authors(articles, top_n=20)

# Visualize
network.plot_top_authors(
    articles,
    top_n=15,
    save_path='results/top_authors.png'
)
```

**Output:**
- Author publication counts
- Collaboration frequencies
- Top author visualization

### 6. Complete Pipeline

Run all analyses at once.

```python
from pubmed_research_assistant import PubMedResearchPipeline

pipeline = PubMedResearchPipeline(
    email='oluwaseun.ajayi@uga.edu',
    output_dir='my_project'
)

articles = pipeline.analyze_topic(
    query='machine learning drug discovery',
    max_results=200,
    project_name='ml_drug_discovery'
)
```

**Generates:**
- `ml_drug_discovery_articles.csv` - Full article data
- `ml_drug_discovery_keywords.png` - Keyword visualization
- `ml_drug_discovery_trends.png` - Publication trends
- `ml_drug_discovery_citations.bib` - BibTeX references
- `ml_drug_discovery_citations_apa.txt` - APA citations
- `ml_drug_discovery_authors.png` - Top authors

## 📁 Project Structure

```
pubmed-research-assistant/
├── pubmed_research_assistant.py  # Main toolkit
├── README.md                      # This file
├── requirements.txt               # Dependencies
├── LICENSE                        # MIT License
├── .gitignore                     # Git ignore rules
├── examples/                      # Example scripts
│   ├── basic_search.py
│   ├── trend_analysis.py
│   └── citation_export.py
├── data/                          # Cache/storage
│   └── README.md
└── results/                       # Analysis outputs
    └── README.md
```

## 🔬 Example Workflows

### Workflow 1: Literature Review for Thesis

```python
from pubmed_research_assistant import PubMedResearchPipeline

pipeline = PubMedResearchPipeline(email='oluwaseun.ajayi@uga.edu')

# Search your research topic
articles = pipeline.analyze_topic(
    query='alzheimer disease biomarkers',
    max_results=500,
    project_name='thesis_literature_review'
)

# Result: Complete literature analysis with citations ready for your thesis!
```

### Workflow 2: Track Research Trends

```python
from pubmed_research_assistant import PubMedSearch, PublicationTrendAnalyzer

searcher = PubMedSearch(email='oluwaseun.ajayi@uga.edu')
analyzer = PublicationTrendAnalyzer()

# Search for topic
pmids = searcher.search('CRISPR therapeutics', max_results=1000)
articles = searcher.fetch_details(pmids)

# Analyze trends
trends = analyzer.analyze_trends(articles, start_year=2012, end_year=2024)
analyzer.plot_trends(trends, save_path='results/crispr_trends.png')

# Shows exponential growth of CRISPR research!
```

### Workflow 3: Find Key Papers and Authors

```python
from pubmed_research_assistant import PubMedSearch, AuthorNetworkAnalyzer

searcher = PubMedSearch(email='oluwaseun.ajayi@uga.edu')
network = AuthorNetworkAnalyzer()

# Search emerging field
pmids = searcher.search('organoid drug screening', max_results=200)
articles = searcher.fetch_details(pmids)

# Find key authors
network.build_network(articles)
top_authors = network.get_most_prolific_authors(articles, top_n=10)

print("Key researchers in this field:")
for author, count in top_authors:
    print(f"  {author}: {count} publications")
```

### Workflow 4: Export Citations for Paper

```python
from pubmed_research_assistant import PubMedSearch, CitationExporter

searcher = PubMedSearch(email='oluwaseun.ajayi@uga.edu')
exporter = CitationExporter()

# Get articles to cite
pmids = searcher.search('proteomics mass spectrometry methods', max_results=50)
articles = searcher.fetch_details(pmids)

# Export for LaTeX paper
exporter.to_bibtex(articles, output_file='results/my_paper_refs.bib')

# Also export APA for word document
exporter.to_apa(articles, output_file='results/my_paper_refs.txt')
```

## 🎯 Real-World Applications

### Academic Research
- **Literature Reviews** - Systematic reviews and meta-analyses
- **Thesis Writing** - Bibliography generation for dissertations
- **Grant Writing** - Identify relevant prior work
- **Staying Current** - Track emerging research trends

### Pharmaceutical/Biotech
- **Competitive Intelligence** - Monitor competitor research
- **Target Validation** - Find publications on drug targets
- **Technology Scouting** - Identify new methodologies
- **Patent Research** - Find prior art and references

### Science Communication
- **Blog Posts** - Find recent studies to discuss
- **Science Writing** - Research background for articles
- **Education** - Find papers for teaching materials

## 📊 PubMed Query Tips

### Field Tags
- `[Title]` - Search in title only
- `[Title/Abstract]` - Title or abstract
- `[Author]` - Author name
- `[Journal]` - Journal name
- `[PDAT]` - Publication date
- `[MeSH Terms]` - Medical subject headings

### Boolean Operators
- `AND` - Both terms must be present
- `OR` - Either term can be present
- `NOT` - Exclude term

### Examples
```python
# Recent COVID-19 research
"COVID-19 AND (2022[PDAT] OR 2023[PDAT])"

# Specific author's work
"Einstein A[Author] AND relativity[Title]"

# Compare two treatments
"(aspirin OR ibuprofen) AND pain"

# Exclude reviews
"cancer therapy NOT Review[Publication Type]"
```

## ⚠️ API Usage Guidelines

### NCBI E-utilities Policies

1. **Email Required**: Always provide your email in the API calls
2. **Rate Limiting**: Max 3 requests per second (handled automatically)
3. **Non-Commercial Use**: Free for academic/non-profit research
4. **Attribution**: Cite PubMed in publications using this data

### Best Practices

```python
# ✅ GOOD: Provide email
searcher = PubMedSearch(email='oluwaseun.ajayi@uga.edu')

# ❌ BAD: No email (works but discouraged)
searcher = PubMedSearch()

# ✅ GOOD: Reasonable max_results
pmids = searcher.search(query, max_results=500)

# ⚠️ CAUTION: Very large requests may take time
pmids = searcher.search(query, max_results=5000)
```

## 🛠️ Customization

### Custom Stop Words

```python
from pubmed_research_assistant import KeywordExtractor

extractor = KeywordExtractor()

# Add domain-specific stop words
extractor.stop_words.update(['study', 'research', 'analysis', 'method'])

keywords = extractor.extract_keywords(text)
```

### Custom Citation Formats

Extend the `CitationExporter` class:

```python
from pubmed_research_assistant import CitationExporter

class CustomExporter(CitationExporter):
    def to_mla(self, articles, output_file=None):
        """Add MLA format export."""
        mla_entries = []
        for article in articles:
            # Format as MLA
            authors = article.get('authors', ['Unknown'])
            first_author = authors[0] if authors else 'Unknown'
            entry = f"{first_author}. \"{article['title']}.\" "
            entry += f"{article['journal']}, {article['year']}."
            mla_entries.append(entry)
        
        mla_string = '\n\n'.join(mla_entries)
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(mla_string)
        
        return mla_string
```

## 🔍 Troubleshooting

### No Results Found

**Issue:** Query returns no results

**Solutions:**
- Verify search terms are in PubMed database
- Try broader search terms
- Remove field tags to search entire record
- Check spelling and syntax

### API Timeouts

**Issue:** Requests timing out

**Solutions:**
- Reduce `max_results` parameter
- Check internet connection
- Try again later (NCBI servers occasionally busy)

### Rate Limit Errors

**Issue:** "Too many requests" error

**Solutions:**
- Tool automatically handles rate limiting with delays
- Reduce batch size
- Add additional delays between searches

## 🌐 Professional Context

This toolkit demonstrates:

- **API Integration** - REST API usage and XML/JSON parsing
- **Data Science Skills** - Text mining, trend analysis, visualization
- **Research Efficiency** - Automation of repetitive tasks
- **Software Engineering** - Modular design, documentation, testing

Perfect for showcasing:
- Bioinformatics skills
- Computational research abilities
- Literature review experience
- Python proficiency

## 🤝 Contributing

Contributions welcome! Areas for enhancement:
- Additional citation formats (MLA, Chicago, etc.)
- Full-text PDF downloading (where available)
- Advanced NLP for abstract summarization
- Machine learning for paper recommendations
- Integration with reference managers (Zotero, Mendeley)
- Network visualization for author collaborations

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Uses NCBI E-utilities API
- Data from PubMed/MEDLINE database
- Thanks to the biomedical research community

## 📧 Contact

**Oluwaseun O. Ajayi**  
PhD Researcher in Chemistry  
University of Georgia

- **GitHub**: [@Oluwaseun-O-Ajayi](https://github.com/Oluwaseun-O-Ajayi)
- **Academic Email**: oluwaseun.ajayi@uga.edu
- **Personal Email**: seunolanikeajayi@gmail.com

## 📖 Citation

If you use this toolkit in your research:

```bibtex
@software{pubmed_research_assistant,
  author = {Oluwaseun O. Ajayi},
  title = {PubMed Research Assistant},
  year = {2024},
  url = {https://github.com/Oluwaseun-O-Ajayi/pubmed-research-assistant}
}
```

## 📚 References

- NCBI E-utilities Documentation: https://www.ncbi.nlm.nih.gov/books/NBK25501/
- PubMed Help: https://pubmed.ncbi.nlm.nih.gov/help/
- E-utilities API: https://eutils.ncbi.nlm.nih.gov/

---

⭐ **Star this repository** if you find it useful for your research!

**Made with ❤️ for researchers and scientists worldwide**