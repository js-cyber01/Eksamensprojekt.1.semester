# Eksamensprojekt

# Beskrivelse

Projektet er udviklet af Jonathan Lykke Schiøth, Kiyan Rohanimanesh & Peter Knudsen som en del af CSOE26 1. semesters eksamensprojekt.

Programmet kan analysere logfiler, undersøge og genkende log-formater, samt oprette og gemme i SQLite database og hertil vise et overblik over logfilernes data og sikkerhedshændelserne.

# Funktioner

```
Analysere logfiler
Undersøge og genkende log-formater
Oprette og gemme i SQLite database
Samler logdata i tabeller
Vise samlet overblik over logfiler
Vise antal af relevante sikkerhedshændelser
```

# Sikkerhedshændelser

Det udviklede program undersøger følgende:

Linux logfiler

```
Antal mislykkede SSH-logins
Antal loginforsøg med ukendte brugere
Antal mislykkede sudo-logins
```

API logfiler

```
Antal AUTHENTICATION_FAILED
Antal AUTHORIZATION_FAILED
Antal RATE_LIMIT_EXCEEDED
```

# Projektets struktur

Projektmappen er opbygget efter denne struktur:

```
Eksamensprojekt/
│
├── README/
│   └── README.md
│
├── main.py
│
├── logs/
│   ├── linux_server.log
│   └── b2b_api.log
│
└── database/
    └── database.db
```

# Sådan køres programmet inkl. nødvendige biblioteker

1. Åbn mappen "eksamensprojekt" i VS code
2. Åbn terminalen i VS code eller anvende Windows Powershell
3. Installer det nødvendige ikke-standard bibliotek Tabulate version: 0.10.0

```
    pip install tabulate==0.10.0
```

4. Start programmet gennem terminalen med "python main.py"