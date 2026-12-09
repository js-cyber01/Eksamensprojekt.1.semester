#Importerer de nødvendige biblioteker
from pathlib import Path
import sqlite3

#Angiver stien til projektmappen
project = Path.cwd()

#Opretter en mappe til databasen, hvis den ikke allerede findes
database_folder = project / "database"
database_folder.mkdir(exist_ok=True)
database_file = database_folder / "database.db"

# Angiver stierne til begge logfiler
linux_file = project / "logs" / "linux_server.log"
api_file = project / "logs" / "b2b_api.log"

#Opretter en forbindelse til SQLite-databasen
connection = sqlite3.connect(database_file)

#Importerer regex-biblioteket til at matche loglinjer
import re

#Definerer regex-mønsteret til at matche linux-loglinjer
linux_pattern = re.compile(
   r"^[A-Z]{1}[a-z]{2} [0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2} b2b-server01 [^:]+: [^\n]+$"
)

#Definerer regex-mønsteret til at matche API-loglinjer
api_pattern = re.compile(
    r"^timestamp=[^|]+\|client_id=[^|]+\|source_ip=[^|]+\|action=[^|]+\|request_id=[^|]+\|(order_id=[^|]+\|)?(product_id=[^|]+\|)?(quantity=[^|]+\|)?auth_status=[^|]+\|result=[^|]+(\|reason=[^|]+)?$"
)

#Definerer en funktion til at læse logfilen
def read_log_lines(file_path):
    """Læser logfilen og returnerer dens linjer"""
    try:
        with open(file_path, "r", encoding="utf-8") as file:
            log_file = file.readlines()

        return log_file

    except FileNotFoundError:
        print("Fejl: Logfilen blev ikke fundet.")
        return None

#Definerer en funktion til at identificere logformatet ud fra filens indhold
def identify_log_format(log_lines):
    for line in log_lines:
        line = line.strip()

        #Undersøger om linjen matcher linux formatet
        if linux_pattern.match(line):
            return "linux"

        #Undersøger om linjen matcher API formatet
        elif api_pattern.match(line):
            return "api"

    #Returnerer "unknown", hvis ingen af formaterne matcher
    return "unknown"

#Definerer en funktion til at parse en linje fra en linux-logfil
def parse_linux_log_line(connection, line):

    #Kontrollerer om linjen matcher linux-formatet
    if not linux_pattern.match(line.strip()):
        return

    #Opdeler linjen i dele baseret på mellemrum
    parts = line.strip().split()

    #Udtræk data fra linjen
    date = parts[0] + " " + parts[1]
    time = parts[2]
    hostname = parts[3]
    process_id = parts[4]
    message = " ".join(parts[5:])

    #Indsætter data i SQLite
    connection.execute(
        "INSERT INTO linux (date, time, hostname, process_id, message) VALUES (?, ?, ?, ?, ?)",
        (date, time, hostname, process_id, message),
    )

#Definerer en funktion til at parse en linje fra en API-logfil
def parse_api_log_line(connection, line):

    if not api_pattern.match(line.strip()):
        return

    #Opdel linjen i dele baseret på pipe-tegnet
    parts = line.strip().split("|")

    #Udtrækker data fra parts-listen baseret på placering
    timestamp = parts[0].split("=")[1]
    client_id = parts[1].split("=")[1]
    source_ip = parts[2].split("=")[1]
    action = parts[3].split("=")[1]
    request_id = parts[4].split("=")[1]

    #Finder auth_status og result baseret på navn
    for part in parts:
        if part.startswith("auth_status="):
            auth_status = part.split("=")[1]
        if part.startswith("result="):
            result = part.split("=")[1]

    # Indsæt data i SQLite
    connection.execute(
        "INSERT INTO api (timestamp, client_id, source_ip, action, request_id, auth_status, result) VALUES (?, ?, ?, ?, ?, ?, ?)",
        (timestamp, client_id, source_ip, action, request_id, auth_status, result),
    )

#Opretter tabellen til linux-logfilerne, hvis den ikke allerede findes
connection.execute('''CREATE TABLE IF NOT EXISTS linux (
   event_id INTEGER PRIMARY KEY,
   date TEXT NOT NULL,
   time TEXT NOT NULL,
   hostname TEXT NOT NULL,
   process_id TEXT NOT NULL,
   message TEXT NOT NULL
)''')

#Opretter tabellen til API-logfilerne, hvis den ikke allerede findes
connection.execute('''CREATE TABLE IF NOT EXISTS api (
    event_id INTEGER PRIMARY KEY,
    timestamp TEXT NOT NULL,
    client_id TEXT NOT NULL,
    source_ip TEXT NOT NULL,
    action TEXT NOT NULL,
    request_id TEXT NOT NULL,
    auth_status TEXT NOT NULL,
    result TEXT NOT NULL
)''')

#Læser logfilerne og gemmer deres linjer i variabler
linux_log_lines = read_log_lines(linux_file)
api_log_lines = read_log_lines(api_file)

#Behandler linux-logfilen
if linux_log_lines is not None:
    if identify_log_format(linux_log_lines) == "linux":
        
        for line in linux_log_lines:
            parse_linux_log_line(connection, line)

    else:
            print("Fejl: Linux-logfilen matcher ikke det forventede format.")

#Behandler API-logfilen
if api_log_lines is not None:
    if identify_log_format(api_log_lines) == "api":
        
        for line in api_log_lines:
            parse_api_log_line(connection, line)

    else:
            print("Fejl: API-logfilen matcher ikke det forventede format.")

#Gemmer ændringerne i databasen
connection.commit()

#Visualiserer antallet af behandlede loglinjer
print("Antal Linux-loglinjer behandlet:", len(linux_log_lines))
print("Antal API-loglinjer behandlet:", len(api_log_lines))

from tabulate import tabulate

#Henter Linux-data fra databasen
linux_log_lines = connection.execute(
    "SELECT event_id, date, time, hostname, process_id, message FROM linux"
).fetchall()

#Henter API-data fra databasen
api_log_lines = connection.execute(
    "SELECT event_id, timestamp, client_id, source_ip, action, request_id, auth_status, result FROM api"
).fetchall()

#Definerer overskrifterne til Linux-tabellen
linux_headers = ["event_id", "date", "time", "hostname", "process_id", "message"]

#Definerer overskrifterne til API-tabellen
api_headers = ["event_id", "timestamp", "client_id", "source_ip", "action", "request_id", "auth_status", "result"]

#Viser Linux-dataene som en tabel
print("\nLinux-logfiler:")
print(tabulate(linux_log_lines, headers=linux_headers, tablefmt="grid"))

#Viser API-dataene som en tabel
print("\nAPI-logfiler:")
print(tabulate(api_log_lines, headers=api_headers, tablefmt="grid"))

#Henter Linux-hændelser fra databasens kolonne "message" for at analysere sikkerhedshændelser
linux_events = connection.execute("SELECT message FROM linux").fetchall()

#Henter API-hændelser fra databasen fra kolonnen "result" for at analysere sikkerhedshændelser
api_events = connection.execute("SELECT result FROM api").fetchall()

#Starter relavante linux tællerne på 0
failed_ssh = 0
unknown_users = 0
failed_sudo = 0

#Starter relevante API tællerne på 0
authentication_failed = 0
authorization_failed = 0
rate_limit_exceeded = 0

#Tæller sikkerhedshændelser i Linux-loggen
for event in linux_events:
    if "Failed password" in event[0]:
        failed_ssh += 1

    if "invalid user" in event[0].lower():
        unknown_users += 1

    if "authentication failure" in event[0]:
        failed_sudo += 1

#Tæller sikkerhedshændelser i API-loggen
for event in api_events:
    if event[0] == "AUTHENTICATION_FAILED":
        authentication_failed += 1

    if event[0] == "AUTHORIZATION_FAILED":
        authorization_failed += 1

    if event[0] == "RATE_LIMIT_EXCEEDED":
        rate_limit_exceeded += 1

#Viser sikkerhedsoverblikket
print("\nSikkerhedsoverblik - Linux:")
print("Mislykkede SSH-login:", failed_ssh)
print("Loginforsøg med ukendte brugere:", unknown_users)
print("Mislykkede sudo-autentificeringer:", failed_sudo)

print("\nSikkerhedsoverblik - API:")
print("AUTHENTICATION_FAILED:", authentication_failed)
print("AUTHORIZATION_FAILED:", authorization_failed)
print("RATE_LIMIT_EXCEEDED:", rate_limit_exceeded)

#Lukker forbindelsen til databasen
connection.close()