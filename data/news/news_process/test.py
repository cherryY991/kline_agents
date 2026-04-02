import requests
from bs4 import BeautifulSoup

url = "https://cointelegraph.com/sitemap/post-1.xml"
r = requests.get(url, timeout=10)
soup = BeautifulSoup(r.text, "xml")

print(len(soup.find_all("tr")))
