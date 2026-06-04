import urllib.request
import bs4
import re 

fp = urllib.request.urlopen("https://www.last.fm/music/System+of+a+Down/+listeners")
mybytes = fp.read()

mystr = mybytes.decode("utf8")
fp.close()

soup = bs4.BeautifulSoup(mystr, 'html.parser')
users = list(set([a['href'].split('/')[-1] for a in soup.find_all('a', href=re.compile(r'^/user/[^/]+$'))]))