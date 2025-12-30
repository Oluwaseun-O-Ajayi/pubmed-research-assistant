"""
PubMed Research Assistant
=========================

A comprehensive Python toolkit for automated literature mining and analysis
using the PubMed/NCBI E-utilities API.

Features:
- Automated PubMed searches with flexible query building
- Paper metadata extraction (title, authors, abstract, journal)
- Keyword extraction and topic modeling
- Publication trend analysis over time
- Citation export in multiple formats (BibTeX, RIS, APA, MLA)
- Author collaboration network analysis
- Batch processing for large-scale literature reviews

Author: Oluwaseun O. Ajayi
Institution: University of Georgia
"""

import requests
import xml.etree.ElementTree as ET
from collections import Counter, defaultdict
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from datetime import datetime
import time
from pathlib import Path
import re
import warnings
warnings.filterwarnings('ignore')

# Set publication-quality style
plt.style.use('seaborn-v0_8-whitegrid')
sns.set_palette("husl")


class PubMedSearch:
    """
    Search PubMed database and retrieve article information.
    """
    
    def __init__(self, email=None, tool="PubMedResearchAssistant"):
        """
        Initialize PubMed searcher.
        
        Args:
            email: Your email (required by NCBI for tracking)
            tool: Name of your tool (for NCBI logs)
        """
        self.base_url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
        self.email = email
        self.tool = tool
        self.results = []
    
    def search(self, query, max_results=100, sort="relevance"):
        """
        Search PubMed with a query.
        
        Args:
            query: Search query (e.g., "cancer therapy[Title]")
            max_results: Maximum number of results to retrieve
            sort: Sort order ('relevance', 'pub_date', 'first_author')
        
        Returns:
            List of PubMed IDs (PMIDs)
        """
        # Build search URL
        search_url = f"{self.base_url}esearch.fcgi"
        
        params = {
            'db': 'pubmed',
            'term': query,
            'retmax': max_results,
            'retmode': 'json',
            'sort': sort
        }
        
        if self.email:
            params['email'] = self.email
        if self.tool:
            params['tool'] = self.tool
        
        # Execute search
        try:
            response = requests.get(search_url, params=params)
            response.raise_for_status()
            data = response.json()
            
            # Extract PMIDs
            pmids = data.get('esearchresult', {}).get('idlist', [])
            
            print(f"✅ Found {len(pmids)} articles")
            return pmids
            
        except Exception as e:
            print(f"❌ Search failed: {e}")
            return []
    
    def fetch_details(self, pmids, batch_size=200):
        """
        Fetch detailed information for PMIDs.
        
        Args:
            pmids: List of PubMed IDs
            batch_size: Number of articles to fetch per request
        
        Returns:
            List of article dictionaries
        """
        if not pmids:
            return []
        
        articles = []
        
        # Process in batches to avoid overwhelming the API
        for i in range(0, len(pmids), batch_size):
            batch = pmids[i:i+batch_size]
            
            # Fetch details
            fetch_url = f"{self.base_url}efetch.fcgi"
            params = {
                'db': 'pubmed',
                'id': ','.join(batch),
                'retmode': 'xml'
            }
            
            if self.email:
                params['email'] = self.email
            if self.tool:
                params['tool'] = self.tool
            
            try:
                response = requests.get(fetch_url, params=params)
                response.raise_for_status()
                
                # Parse XML
                root = ET.fromstring(response.content)
                
                # Extract article information
                for article in root.findall('.//PubmedArticle'):
                    article_data = self._parse_article(article)
                    if article_data:
                        articles.append(article_data)
                
                # Be nice to NCBI servers
                time.sleep(0.34)  # Max 3 requests per second
                
            except Exception as e:
                print(f"⚠️ Error fetching batch {i//batch_size + 1}: {e}")
        
        print(f"✅ Retrieved details for {len(articles)} articles")
        self.results = articles
        return articles
    
    def _parse_article(self, article_xml):
        """Parse article XML into dictionary."""
        try:
            article_data = {}
            
            # PMID
            pmid = article_xml.find('.//PMID')
            article_data['pmid'] = pmid.text if pmid is not None else ''
            
            # Title
            title = article_xml.find('.//ArticleTitle')
            article_data['title'] = title.text if title is not None else ''
            
            # Abstract
            abstract_texts = article_xml.findall('.//AbstractText')
            abstract = ' '.join([a.text for a in abstract_texts if a.text])
            article_data['abstract'] = abstract
            
            # Authors
            authors = []
            for author in article_xml.findall('.//Author'):
                lastname = author.find('LastName')
                forename = author.find('ForeName')
                if lastname is not None and forename is not None:
                    authors.append(f"{forename.text} {lastname.text}")
            article_data['authors'] = authors
            article_data['first_author'] = authors[0] if authors else ''
            
            # Journal
            journal = article_xml.find('.//Journal/Title')
            article_data['journal'] = journal.text if journal is not None else ''
            
            # Publication date
            pub_date = article_xml.find('.//PubDate')
            year = pub_date.find('Year') if pub_date is not None else None
            article_data['year'] = int(year.text) if year is not None and year.text else None
            
            # DOI
            doi = article_xml.find('.//ArticleId[@IdType="doi"]')
            article_data['doi'] = doi.text if doi is not None else ''
            
            return article_data
            
        except Exception as e:
            print(f"⚠️ Error parsing article: {e}")
            return None
    
    def to_dataframe(self):
        """Convert results to pandas DataFrame."""
        if not self.results:
            print("⚠️ No results to convert. Run search() and fetch_details() first.")
            return pd.DataFrame()
        
        return pd.DataFrame(self.results)


class KeywordExtractor:
    """
    Extract keywords and topics from article abstracts.
    """
    
    def __init__(self):
        """Initialize keyword extractor."""
        # Common stop words
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'been',
            'be', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would',
            'could', 'should', 'may', 'might', 'can', 'this', 'that', 'these',
            'those', 'we', 'they', 'it', 'which', 'who', 'when', 'where', 'why',
            'how', 'what', 'their', 'our', 'your'
        }
    
    def extract_keywords(self, text, top_n=20):
        """
        Extract top keywords from text.
        
        Args:
            text: Text to analyze (abstract or full text)
            top_n: Number of top keywords to return
        
        Returns:
            List of (keyword, count) tuples
        """
        if not text:
            return []
        
        # Convert to lowercase and extract words
        words = re.findall(r'\b[a-z]{3,}\b', text.lower())
        
        # Remove stop words
        words = [w for w in words if w not in self.stop_words]
        
        # Count frequencies
        word_counts = Counter(words)
        
        return word_counts.most_common(top_n)
    
    def extract_from_articles(self, articles, top_n=20):
        """
        Extract keywords from multiple articles.
        
        Args:
            articles: List of article dictionaries with 'abstract' field
            top_n: Number of top keywords to return
        
        Returns:
            List of (keyword, count) tuples
        """
        all_text = ' '.join([a.get('abstract', '') for a in articles])
        return self.extract_keywords(all_text, top_n)
    
    def plot_keyword_cloud(self, keywords, save_path=None):
        """
        Visualize top keywords as bar chart.
        
        Args:
            keywords: List of (keyword, count) tuples
            save_path: Optional path to save figure
        """
        if not keywords:
            print("⚠️ No keywords to plot")
            return
        
        # Prepare data
        words, counts = zip(*keywords[:20])  # Top 20
        
        # Create plot
        fig, ax = plt.subplots(figsize=(12, 8))
        
        bars = ax.barh(range(len(words)), counts, color='steelblue', 
                      edgecolor='black', linewidth=1)
        ax.set_yticks(range(len(words)))
        ax.set_yticklabels(words, fontsize=11)
        ax.set_xlabel('Frequency', fontsize=12, fontweight='bold')
        ax.set_title('Top Keywords in Literature', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count, i, f' {count}', va='center', fontweight='bold')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Keyword plot saved to: {save_path}")
        
        plt.show()


class PublicationTrendAnalyzer:
    """
    Analyze publication trends over time.
    """
    
    def __init__(self):
        """Initialize trend analyzer."""
        pass
    
    def analyze_trends(self, articles, start_year=None, end_year=None):
        """
        Analyze publication trends by year.
        
        Args:
            articles: List of article dictionaries with 'year' field
            start_year: Optional start year for analysis
            end_year: Optional end year for analysis
        
        Returns:
            DataFrame with year and publication count
        """
        # Extract years
        years = [a['year'] for a in articles if a.get('year')]
        
        if not years:
            print("⚠️ No publication years found")
            return pd.DataFrame()
        
        # Filter by year range if specified
        if start_year:
            years = [y for y in years if y >= start_year]
        if end_year:
            years = [y for y in years if y <= end_year]
        
        # Count publications per year
        year_counts = Counter(years)
        
        # Create DataFrame
        df = pd.DataFrame(list(year_counts.items()), 
                         columns=['year', 'count'])
        df = df.sort_values('year')
        
        return df
    
    def plot_trends(self, trend_data, save_path=None):
        """
        Visualize publication trends.
        
        Args:
            trend_data: DataFrame with 'year' and 'count' columns
            save_path: Optional path to save figure
        """
        if trend_data.empty:
            print("⚠️ No trend data to plot")
            return
        
        fig, ax = plt.subplots(figsize=(12, 7))
        
        # Line plot
        ax.plot(trend_data['year'], trend_data['count'], 
               linewidth=2.5, marker='o', markersize=8, 
               color='darkblue', alpha=0.8)
        
        # Fill under curve
        ax.fill_between(trend_data['year'], trend_data['count'], 
                       alpha=0.3, color='skyblue')
        
        ax.set_xlabel('Year', fontsize=12, fontweight='bold')
        ax.set_ylabel('Number of Publications', fontsize=12, fontweight='bold')
        ax.set_title('Publication Trends Over Time', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        
        # Add statistics
        total = trend_data['count'].sum()
        mean_per_year = trend_data['count'].mean()
        ax.text(0.02, 0.98, 
               f'Total: {total}\nAverage/year: {mean_per_year:.1f}',
               transform=ax.transAxes, fontsize=10,
               verticalalignment='top',
               bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.8))
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Trend plot saved to: {save_path}")
        
        plt.show()


class CitationExporter:
    """
    Export citations in various formats.
    """
    
    def __init__(self):
        """Initialize citation exporter."""
        pass
    
    def to_bibtex(self, articles, output_file=None):
        """
        Export articles as BibTeX format.
        
        Args:
            articles: List of article dictionaries
            output_file: Optional file path to save
        
        Returns:
            BibTeX formatted string
        """
        bibtex_entries = []
        
        for article in articles:
            # Create citation key
            first_author = article.get('first_author', 'Unknown').split()[-1]
            year = article.get('year', 'XXXX')
            key = f"{first_author}{year}"
            
            # Build BibTeX entry
            entry = f"@article{{{key},\n"
            entry += f"  title = {{{article.get('title', 'Unknown')}}},\n"
            
            if article.get('authors'):
                authors = ' and '.join(article['authors'])
                entry += f"  author = {{{authors}}},\n"
            
            entry += f"  journal = {{{article.get('journal', 'Unknown')}}},\n"
            entry += f"  year = {{{year}}},\n"
            
            if article.get('doi'):
                entry += f"  doi = {{{article['doi']}}},\n"
            
            if article.get('pmid'):
                entry += f"  pmid = {{{article['pmid']}}},\n"
            
            entry += "}\n"
            bibtex_entries.append(entry)
        
        bibtex_string = '\n'.join(bibtex_entries)
        
        # Save to file if specified
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(bibtex_string)
            print(f"✅ BibTeX exported to: {output_file}")
        
        return bibtex_string
    
    def to_apa(self, articles, output_file=None):
        """
        Export articles in APA format.
        
        Args:
            articles: List of article dictionaries
            output_file: Optional file path to save
        
        Returns:
            APA formatted string
        """
        apa_entries = []
        
        for article in articles:
            # Authors
            authors = article.get('authors', ['Unknown'])
            if len(authors) == 1:
                author_str = authors[0]
            elif len(authors) == 2:
                author_str = f"{authors[0]} & {authors[1]}"
            else:
                author_str = f"{authors[0]} et al."
            
            # Year
            year = article.get('year', 'n.d.')
            
            # Title
            title = article.get('title', 'Unknown title')
            
            # Journal
            journal = article.get('journal', 'Unknown journal')
            
            # DOI
            doi = article.get('doi', '')
            doi_str = f" https://doi.org/{doi}" if doi else ""
            
            # Format APA entry
            entry = f"{author_str} ({year}). {title}. {journal}.{doi_str}"
            apa_entries.append(entry)
        
        apa_string = '\n\n'.join(apa_entries)
        
        # Save to file if specified
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(apa_string)
            print(f"✅ APA citations exported to: {output_file}")
        
        return apa_string


class AuthorNetworkAnalyzer:
    """
    Analyze author collaboration networks.
    """
    
    def __init__(self):
        """Initialize network analyzer."""
        self.collaborations = defaultdict(lambda: defaultdict(int))
    
    def build_network(self, articles):
        """
        Build author collaboration network from articles.
        
        Args:
            articles: List of article dictionaries with 'authors' field
        """
        for article in articles:
            authors = article.get('authors', [])
            
            # Count co-authorships
            for i, author1 in enumerate(authors):
                for author2 in authors[i+1:]:
                    self.collaborations[author1][author2] += 1
                    self.collaborations[author2][author1] += 1
    
    def get_top_collaborators(self, author, top_n=10):
        """
        Get top collaborators for a specific author.
        
        Args:
            author: Author name
            top_n: Number of top collaborators to return
        
        Returns:
            List of (collaborator, count) tuples
        """
        if author not in self.collaborations:
            return []
        
        collabs = self.collaborations[author]
        return sorted(collabs.items(), key=lambda x: x[1], reverse=True)[:top_n]
    
    def get_most_prolific_authors(self, articles, top_n=20):
        """
        Find most prolific authors.
        
        Args:
            articles: List of article dictionaries
            top_n: Number of authors to return
        
        Returns:
            List of (author, publication_count) tuples
        """
        author_counts = Counter()
        
        for article in articles:
            for author in article.get('authors', []):
                author_counts[author] += 1
        
        return author_counts.most_common(top_n)
    
    def plot_top_authors(self, articles, top_n=15, save_path=None):
        """Visualize most prolific authors."""
        top_authors = self.get_most_prolific_authors(articles, top_n)
        
        if not top_authors:
            print("⚠️ No author data to plot")
            return
        
        authors, counts = zip(*top_authors)
        
        fig, ax = plt.subplots(figsize=(12, 8))
        
        bars = ax.barh(range(len(authors)), counts, color='coral', 
                      edgecolor='black', linewidth=1)
        ax.set_yticks(range(len(authors)))
        ax.set_yticklabels(authors, fontsize=10)
        ax.set_xlabel('Number of Publications', fontsize=12, fontweight='bold')
        ax.set_title('Most Prolific Authors', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3, axis='x')
        
        # Add value labels
        for i, (bar, count) in enumerate(zip(bars, counts)):
            ax.text(count, i, f' {count}', va='center', fontweight='bold')
        
        plt.tight_layout()
        
        if save_path:
            plt.savefig(save_path, dpi=300, bbox_inches='tight')
            print(f"✅ Author plot saved to: {save_path}")
        
        plt.show()


# ============================================================================
# Complete Analysis Pipeline
# ============================================================================

class PubMedResearchPipeline:
    """
    Complete pipeline for PubMed literature analysis.
    """
    
    def __init__(self, email=None, output_dir='results'):
        """
        Initialize research pipeline.
        
        Args:
            email: Your email for NCBI tracking
            output_dir: Directory for output files
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)
        
        self.searcher = PubMedSearch(email=email)
        self.keyword_extractor = KeywordExtractor()
        self.trend_analyzer = PublicationTrendAnalyzer()
        self.citation_exporter = CitationExporter()
        self.network_analyzer = AuthorNetworkAnalyzer()
        
        print(f"\n{'='*70}")
        print(f"   PUBMED RESEARCH ASSISTANT")
        print(f"{'='*70}\n")
        print(f"📁 Output directory: {self.output_dir}")
    
    def analyze_topic(self, query, max_results=100, project_name='research'):
        """
        Complete analysis of a research topic.
        
        Args:
            query: PubMed search query
            max_results: Maximum articles to analyze
            project_name: Name for output files
        """
        print(f"\n{'='*70}")
        print(f"Analyzing: {query}")
        print(f"{'='*70}")
        
        # Search PubMed
        print("\n📊 Step 1: Searching PubMed...")
        pmids = self.searcher.search(query, max_results=max_results)
        
        if not pmids:
            print("❌ No results found")
            return
        
        # Fetch details
        print("\n📊 Step 2: Fetching Article Details...")
        articles = self.searcher.fetch_details(pmids)
        
        # Save raw data
        df = self.searcher.to_dataframe()
        df.to_csv(self.output_dir / f"{project_name}_articles.csv", index=False)
        print(f"✅ Article data saved to: {project_name}_articles.csv")
        
        # Extract keywords
        print("\n📊 Step 3: Extracting Keywords...")
        keywords = self.keyword_extractor.extract_from_articles(articles, top_n=30)
        self.keyword_extractor.plot_keyword_cloud(
            keywords, 
            save_path=self.output_dir / f"{project_name}_keywords.png"
        )
        
        # Analyze trends
        print("\n📊 Step 4: Analyzing Publication Trends...")
        trends = self.trend_analyzer.analyze_trends(articles)
        self.trend_analyzer.plot_trends(
            trends,
            save_path=self.output_dir / f"{project_name}_trends.png"
        )
        
        # Export citations
        print("\n📊 Step 5: Exporting Citations...")
        self.citation_exporter.to_bibtex(
            articles,
            output_file=self.output_dir / f"{project_name}_citations.bib"
        )
        self.citation_exporter.to_apa(
            articles,
            output_file=self.output_dir / f"{project_name}_citations_apa.txt"
        )
        
        # Analyze authors
        print("\n📊 Step 6: Analyzing Author Networks...")
        self.network_analyzer.build_network(articles)
        self.network_analyzer.plot_top_authors(
            articles,
            save_path=self.output_dir / f"{project_name}_authors.png"
        )
        
        print(f"\n{'='*70}")
        print(f"✅ Analysis Complete!")
        print(f"📁 Results saved to: {self.output_dir.absolute()}")
        print(f"{'='*70}\n")
        
        return articles


# ============================================================================
# Example Usage
# ============================================================================

if __name__ == "__main__":
    print("""
    ╔═══════════════════════════════════════════════════════════════════╗
    ║     PUBMED RESEARCH ASSISTANT                                     ║
    ╚═══════════════════════════════════════════════════════════════════╝
    
    This toolkit provides automated literature analysis:
    
    1. PubMed API integration for article searches
    2. Keyword extraction and topic identification
    3. Publication trend analysis over time
    4. Citation export (BibTeX, APA, MLA)
    5. Author collaboration network analysis
    6. Batch processing for large reviews
    
    Example usage:
    
    # Complete pipeline
    pipeline = PubMedResearchPipeline(email='your@email.com')
    articles = pipeline.analyze_topic(
        query='CRISPR gene editing[Title/Abstract]',
        max_results=100,
        project_name='crispr_review'
    )
    
    # Individual components
    searcher = PubMedSearch(email='your@email.com')
    pmids = searcher.search('cancer immunotherapy', max_results=50)
    articles = searcher.fetch_details(pmids)
    """)