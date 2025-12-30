"""
Quick test script for PubMed Research Assistant
"""
from pubmed_research_assistant import PubMedResearchPipeline, PubMedSearch, KeywordExtractor

print("🧪 Testing PubMed Research Assistant...\n")

# Test 1: Initialize
print("Test 1: Initializing searcher...")
try:
    searcher = PubMedSearch(email="oluwaseun.ajayi@uga.edu")
    print("✅ Searcher initialized successfully!\n")
except Exception as e:
    print(f"❌ Error: {e}\n")
    exit()

# Test 2: Small search
print("Test 2: Performing small search (5 papers)...")
try:
    pmids = searcher.search(query="aspirin", max_results=5)
    print(f"✅ Found {len(pmids)} PMIDs!\n")
    
    if pmids:
        print(f"First PMID: {pmids[0]}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")
    exit()

# Test 3: Fetch details
print("Test 3: Fetching article details...")
try:
    articles = searcher.fetch_details(pmids)
    print(f"✅ Retrieved {len(articles)} articles!\n")
    
    if articles:
        article = articles[0]
        print("First article:")
        print(f"  Title: {article.get('title', 'N/A')[:80]}...")
        print(f"  Year: {article.get('year', 'N/A')}")
        print(f"  PMID: {article.get('pmid', 'N/A')}\n")
except Exception as e:
    print(f"❌ Error: {e}\n")
    exit()

# Test 4: Save to CSV
print("Test 4: Saving results to CSV...")
try:
    df = searcher.to_dataframe()
    df.to_csv("results/test_search.csv", index=False)
    print("✅ Results saved successfully!\n")
except Exception as e:
    print(f"❌ Error: {e}\n")

# Test 5: Extract keywords
print("Test 5: Extracting keywords...")
try:
    extractor = KeywordExtractor()
    keywords = extractor.extract_from_articles(articles, top_n=5)
    print("✅ Top 5 keywords:")
    for word, count in keywords:
        print(f"   - {word}: {count}")
    print()
except Exception as e:
    print(f"❌ Error: {e}\n")

print("🎉 All tests completed!")
print("\n💡 Next: Try the full pipeline with:")
print("   python examples/basic_search.py")