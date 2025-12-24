# MBO4-2nd-year-Formula-1-ticket-sales-system
2nd year of Expert IT systems and devices. This is a school project of Python and Powershell. 
"Don't copy all. Menneer Brummelen kent mijn coderen stijl. Plus, I am the only one who build crazy shit in the classroom."
F1 Tickets 4U: Project Summary
F1 Tickets 4U uses PyQt5 and SQL to automate ticket sales. It tracks customers and GPs with real-time stock updates, featuring an F1-themed UI and precise timestamps.
## Projectoverzicht: F1 Tickets 4U
### 1. Doelstelling
De opdracht behelst het ontwikkelen van een robuuste desktopapplicatie voor het beheren van ticketverkoop voor Formule 1-races. Het systeem fungeert als een brug tussen de klant en de race-organisator, waarbij gegevensintegriteit en gebruikerservaring centraal staan.

### 2. Functionele Eisen
De applicatie moet voldoen aan de volgende kernfunctionaliteiten:

Dynamisch Voorraadbeheer: De beschikbare tickets voor een Grand Prix moeten automatisch worden bijgewerkt in de database na elke succesvolle verkoop.

Klantbeheer: Het systeem moet nieuwe klanten kunnen registreren en bestaande klanten herkennen op basis van een uniek e-mailadres.

Bestelhistorie: Gebruikers moeten in staat zijn om op basis van klantgegevens (e-mail) hun eerdere bestellingen op te roepen.

Beheerdersoverzicht: Een centraal dashboard waarin alle transacties, inclusief totalen en tijdstippen, inzichtelijk zijn voor de organisatie.

### 3. Systeemarchitectuur
Het project is opgebouwd volgens een Client-Server model:

Frontend (De User Interface): Ontwikkeld met het PyQt framework. De focus ligt hier op een intuïtieve navigatie door middel van een "stacked interface", waardoor de gebruiker nooit het overzicht verliest tussen bestellen en zoeken.

Middleware (De Verbinding): Gebruik van ODBC-drivers om veilige en stabiele communicatie tussen de applicatie en de database te garanderen.

Backend (De Database): Een relationele SQL-database die zorgt voor de opslag en beveiliging van data.

### 4. Databaseontwerp (ERD)
Het hart van de applicatie is de relationele database. Deze bestaat uit drie onderling verbonden entiteiten:

Klanten: Slaat alle relevante adres- en contactgegevens op.

GPs (Grand Prix): Beheert de racekalender, inclusief prijzen en ticket-quota.

Bestellingen: De centrale tabel die klant en race aan elkaar koppelt. Deze tabel legt cruciale metadata vast, zoals de berekende totaalprijs en het exacte tijdstip (tijdstempel) van de aankoop.

### 5. UI/UX Designfilosofie
Er is gekozen voor een specifiek "F1-Thema" om de merkbeleving te versterken:

Visuele Hiërarchie: Gebruik van een donker kleurenschema met contrasterend "F1-rood" voor belangrijke actieknoppen.

Responsiviteit: De interface past zich aan de venstergrootte aan, waarbij visuele elementen (zoals logo's en auto-afbeeldingen) hun positie behouden voor een consistente ervaring.

Gebruikersfeedback: Het systeem geeft actieve feedback via dialoogvensters bij succesvolle acties of foutmeldingen (zoals uitverkochte tickets).

### 6. Integriteit en Validatie
Een belangrijk onderdeel van de opdracht is het voorkomen van foutieve data:

Datum-validatie: Er kunnen geen tickets worden gekocht voor races die al in het verleden liggen.

Voorraad-validatie: Het systeem blokkeert verkopen die de beschikbare voorraad overschrijden.

Transactie-beheer: Wijzigingen in de database worden alleen definitief gemaakt (commit) als alle stappen van de bestelling succesvol zijn doorlopen.
