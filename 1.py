import  requests
url = "https://ethiopia-map-customization.vercel.app/"
r= requests.get(url)
# print(r.status_code)
print(r.text)