import logging

# Try to import the correct package
try:
    from ddgs import DDGS
    print("Using ddgs package for web search")
except ImportError:
    try:
        from duckduckgo_search import DDGS
        print("Using duckduckgo_search package for web search")
    except ImportError:
        print("No DuckDuckGo package found. Web search will not work.")
        DDGS = None

logger = logging.getLogger(__name__)

class WebSearchTool:
    def __init__(self):
        if DDGS is None:
            self.ddgs = None
            print("⚠ Web search not available - missing package")
        else:
            try:
                self.ddgs = DDGS()
                print("✓ Web search initialized")
            except Exception as e:
                print(f"⚠ Web search initialization failed: {e}")
                self.ddgs = None
    
    def search(self, query, max_results=5):
        """Search the web for information"""
        if not self.ddgs:
            return []
        
        try:
            results = []
            # Use a timeout to prevent hanging
            import time
            start_time = time.time()
            
            # Limit search time to 10 seconds
            for result in self.ddgs.text(query, max_results=max_results, timeout=5):
                if time.time() - start_time > 10:
                    print("Search timeout reached")
                    break
                results.append({
                    "title": result.get('title', ''),
                    "body": result.get('body', ''),
                    "href": result.get('href', '')
                })
            return results
        except Exception as e:
            logger.error(f"Search error: {e}")
            return []
    
    def format_results(self, results):
        """Format search results as a string"""
        if not results:
            return "No search results found."
        
        formatted = "Web Search Results:\n\n"
        for i, result in enumerate(results[:3], 1):
            formatted += f"{i}. {result['title']}\n"
            formatted += f"   {result['body'][:200]}...\n"
            formatted += f"   Source: {result['href']}\n\n"
        return formatted