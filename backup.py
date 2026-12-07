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