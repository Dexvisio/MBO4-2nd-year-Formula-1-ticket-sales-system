-- Select the database to use for table creation.
-- Make sure this database exists before running the script.
USE F1_Tickets4U;
GO

-- =================================================================
-- 1. Klanten (Customers) Table
-- Stores customer details and their hashed password for login.
-- =================================================================
CREATE TABLE klanten (
    klant_id INT PRIMARY KEY IDENTITY(1,1),
    voornaam VARCHAR(50) NOT NULL,
    tussenvoegsel VARCHAR(20) NULL,
    achternaam VARCHAR(50) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    -- NEW: Added a column to store the hashed password.
    -- The length (64) matches the output of the SHA256 hash from the Python script.
    wachtwoord NVARCHAR(64) NOT NULL,
    telefoonnummer VARCHAR(20) NULL,
    straatnaam VARCHAR(100) NULL,
    huisnummer INT NULL,
    huisnummer_toevoeging VARCHAR(10) NULL,
    postcode VARCHAR(20) NULL,
    woonplaats VARCHAR(50) NULL,
    land VARCHAR(50) NULL -- Increased size to match the 'gps' table land column.
);
GO
PRINT 'SUCCESS: Table "klanten" created successfully with a password column.';
GO

-- =================================================================
-- 2. GPs (Grand Prix) Table
-- Stores information about each Formula 1 Grand Prix event.
-- =================================================================
CREATE TABLE gps (
    gp_id INT PRIMARY KEY IDENTITY(1,1),
    naam VARCHAR(100) NOT NULL,
    land VARCHAR(50) NOT NULL,
    circuit VARCHAR(100) NOT NULL,
    datum DATE NOT NULL,
    ticket_prijs DECIMAL(8, 2) NOT NULL,
    tickets_beschikbaar INT NOT NULL
);
GO
PRINT 'SUCCESS: Table "gps" created successfully.';
GO

-- =================================================================
-- 3. Bestellingen (Orders) Table
-- Links customers and Grand Prix events to create an order.
-- =================================================================
CREATE TABLE bestellingen (
    bestelling_id INT PRIMARY KEY IDENTITY(1,1),
    gp_id INT NOT NULL,
    klant_id INT NOT NULL,
    grand_prix VARCHAR(100) NOT NULL, -- Increased size to match 'gps.naam'.
    aantal_tickets INT NOT NULL,
    totaalprijs DECIMAL(10, 2) NOT NULL,
    besteldatum DATETIME NOT NULL DEFAULT GETDATE(),

    -- Foreign key constraints to ensure data integrity.
    CONSTRAINT FK_bestellingen_klanten FOREIGN KEY (klant_id) REFERENCES klanten(klant_id),
    CONSTRAINT FK_bestellingen_gps FOREIGN KEY (gp_id) REFERENCES gps(gp_id)
);
GO
PRINT 'SUCCESS: Table "bestellingen" created with DATETIME and relationships configured.';
GO

-- =================================================================
-- 4. Medewerkers (Employees/Agents) Table
-- For agent login.
-- =================================================================
CREATE TABLE medewerkers (
    id INT PRIMARY KEY IDENTITY(1,1),
    gebruikersnaam NVARCHAR(50) NOT NULL UNIQUE,
    -- SECURITY WARNING: This stores a plain-text password.
    -- Your Python code for agent login should be updated to use hashing,
    -- similar to the customer login, for proper security.
    wachtwoord NVARCHAR(50) NOT NULL
);
GO
PRINT 'SUCCESS: Table "medewerkers" created.';
GO

-- =================================================================
-- 5. Default Agent/Admin User
-- Insert a default user for testing the agent portal.
-- =================================================================
TRUNCATE TABLE medewerkers;
GO

-- IMPORTANT: The password 'admin' is stored as plain text.
-- This is necessary for your current Python agent login logic to work
INSERT INTO medewerkers (gebruikersnaam, wachtwoord) VALUES ('admin', 'admin');
GO
PRINT 'SUCCESS: Default admin user (login: admin, password: admin) inserted.';
GO