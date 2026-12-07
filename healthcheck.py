import requests
from datetime import datetime

URLS = {
    "Backend": "http://localhost/api/health",
    "Frontend": "http://localhost/",
}

def is_up(url):
    try:
        return requests.get(url, timeout=5).status_code == 200
    except requests.RequestException:
        return False

with open("/home/matvey/healthcheck.log", "a") as log:
    for name, url in URLS.items():
        ok = is_up(url)
        now = datetime.now().strftime("%Y/%m/%d %H:%M:%S")
        stdout=(f"[{now}] [{'OK' if ok else 'ERROR'}] {name} is {'available' if ok else 'down'}\n")
        log.write(stdout)
        print(stdout, end="")