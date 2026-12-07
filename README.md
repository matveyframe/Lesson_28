1) Докеризовать приложение https://github.com/anestesia001/task-manager-37
   
 ```
  services:

  MariaDB:
    image: mariadb:12.3-noble
    container_name: MariaDB
    env_file: .env
    volumes:
      - mariadb_data:/var/lib/mysql
      - ./database/init.sql:/docker-entrypoint-initdb.d/init.sql:ro
    ports:
      - "127.0.0.1:3306:3306"
    healthcheck:
      test: ["CMD", "healthcheck.sh", "--connect", "--innodb_initialized"]
      interval: 10s
      timeout: 5s
      retries: 5
    restart: unless-stopped

  Backend:
    image: python:3.12-slim
    container_name: Backend
    working_dir: /app
    env_file: .env
    volumes:
      - ./backend:/app
    command: sh -c "pip install --no-cache-dir -r requirements.txt && uvicorn app:app --host 0.0.0.0 --port 8000"
    depends_on:
      MariaDB:
        condition: service_healthy
    restart: unless-stopped

  Frontend:
    image: python:3.12-slim
    container_name: Frontend
    working_dir: /app
    env_file:
      - .env
    volumes:
      - ./frontend:/app
    command: sh -c "pip install --no-cache-dir -r requirements.txt && gunicorn --bind 0.0.0.0:8080 app:app"
    depends_on:
      - Backend
    restart: unless-stopped

  Nginx:
    image: nginx:alpine
    container_name: Nginx
    ports:
      - "80:80"
    volumes:
      - ./nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
    depends_on:
      - Frontend
      - Backend
    restart: unless-stopped


volumes:
  mariadb_data:
```

![](https://github.com/matveyframe/Lesson_28/blob/main/task1_result.PNG "Logo Title Text 1")


2) Добавить к приложению nginx в роли reverse proxy


 ```
server {
    listen 80;
    server_name __;

    location / {
        proxy_pass http://frontend:8080;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /api/ {
        proxy_pass http://backend:8000/;

        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /docs {
        proxy_pass http://backend:8000/docs;

        proxy_set_header Host $host;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /openapi.json {
        proxy_pass http://backend:8000/openapi.json;
        proxy_set_header Host $host;
    }
}
```

![](https://github.com/matveyframe/Lesson_28/blob/main/task2_result.PNG "Logo Title Text 1")


3) Написать скрипт, который проверяет ответы эндпоинтов /health и /ready и записывает в лог результат в примерно таком формате

 ```
[2026/11/24 13:26:11] [OK[ backend is available
[2026/11/24 13:26:11] [OK] frontend is available
[2026/11/24 13:26:11] [ERROR] backend is down
```

 ```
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
```

![](https://github.com/matveyframe/Lesson_28/blob/main/task3_result.PNG "Logo Title Text 1")


4) Написать скрипт, который выполняет бэкап и восстановление из бэкапа базы данных.

 ```
import subprocess
from datetime import datetime
from pathlib import Path

BACKUP_DIR = Path.home()

DUMP = 'mariadb-dump -u root -p"$MARIADB_ROOT_PASSWORD" taskmanager'
LOAD = 'mariadb -u root -p"$MARIADB_ROOT_PASSWORD" taskmanager'

action = input("1 - Backup, 2 - Restore: ")

if action == "1":
    filename = BACKUP_DIR / f"backup_{datetime.now():%Y-%m-%d_%H-%M-%S}.sql"
    with open(filename, "w") as f:
        subprocess.run(["docker", "exec", "MariaDB", "sh", "-c", DUMP], stdout=f, check=True)
    print(f"Backup created: {filename}")

elif action == "2":
    filename = BACKUP_DIR / input("Backup filename: ")
    with open(filename) as f:
        subprocess.run(["docker", "exec", "-i", "MariaDB", "sh", "-c", LOAD], stdin=f, check=True)
    print("Backup restored")
```

![](https://github.com/matveyframe/Lesson_28/blob/main/task4_result.PNG "Logo Title Text 1")




