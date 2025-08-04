import requests
from bs4 import BeautifulSoup
url = "https://ethiopia-map-customization.vercel.app/"
r = requests.get(url)
soup = BeautifulSoup(r.text,"lxml")
print (soup)