from tools import *

results=search_web("AI agents software development",max_results=3)
print("\nSearch results\n")
for result in results:
    print(result['title'])
    print(result['url'])
    print(result['snippet'])
    print()

if results:
    text=read_webpage(results[0]['url'])
    print("\nWebPage text\n")
    print(text[:2000])