import time
import requests
import json
from utils import datetime_generator

class SearchService:
    """
    Provide web search tools via Serper.dev and Tavily API for fetching job results on the internet
    """

    def __init__(self, serper_api_key, tavily_client, serper_queries, tavily_queries):
        self.serper_api_key = serper_api_key
        self.tavily_client = tavily_client
        self.serper_queries = serper_queries
        self.tavily_queries = tavily_queries


    def serper_web_search(self):
        """
        Search on Google using Serper.dev API.
        """
        url = "https://google.serper.dev/search"
        headers = {
            'X-API-KEY': self.serper_api_key,
            'Content-Type': 'application/json'
        }
        
        all_results = []
        for i, q in enumerate(self.serper_queries):
            try:
                payload = json.dumps({
                    "q": q,
                    "num": 50,
                    "tbs": "qdr:m" # To filter results to past month
                })

                response = requests.request("POST", url, headers=headers, data=payload)
                data = response.json()

                # Collect organic
                all_results.extend([
                    {**item, "searched_via": "serper"}
                    for item in data.get("organic", [])
                ])

                print(f"Serper Search Iteration {i + 1} Finished")
                time.sleep(1)
            except Exception as e:
                print(f"[Serper ERROR] Search Iteration {i + 1} failed: {e}")
                continue

        return all_results


    def tavily_web_search(self):
        """
        Perform semantic web search using Tavily API.
        """
        all_tavily_results = []

        for i, q in enumerate(self.tavily_queries):
            try:
                # Tavily search
                response = self.tavily_client.search(
                    query=q,
                    search_depth="advanced",
                    max_results=50,
                    include_answer=False,
                    include_raw_content=False,
                    include_images=False
                )
                print(f"Tavily Search Iteration {i + 1} Finished")

                all_tavily_results.extend([
                    {
                        "title": result['title'],
                        "link": result['url'],
                        "text": result.get('content'),
                        "searched_via": "tavily"
                    }
                    for result in response.get('results', [])
                ])
                time.sleep(1)
            except Exception as e:
                print(f"[Tavily ERROR] Search Iteration {i + 1} failed: {e}")
                continue

        return all_tavily_results


    def run_web_search(self):
        """
        Run all API modules together
        """
        serp_search_results = self.serper_web_search()
        exa_search_results = self.tavily_web_search()
        print(f"Web search has been finished\nSerper: {len(serp_search_results)}\nTavily: {len(exa_search_results)}")

        return serp_search_results, exa_search_results
