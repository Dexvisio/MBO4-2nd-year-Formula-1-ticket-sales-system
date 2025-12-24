-- Selecteer de database waarin we de data willen invoegen
USE F1_Tickets4U;
GO

-- Voeg een aantal Grand Prix evenementen toe aan de gps tabel
-- Deze query bevat nu de 'land' kolom en gebruikt de correcte 'ticket_prijs' kolomnaam
INSERT INTO gps (naam, land, circuit, datum, ticket_prijs, tickets_beschikbaar) VALUES
('Dutch Grand Prix', 'Netherlands', 'Circuit Zandvoort', '2025-08-31', 350.00, 5000),
('Belgian Grand Prix', 'Belgium', 'Circuit de Spa-Francorchamps', '2025-07-27', 275.50, 4500),
('Italian Grand Prix', 'Italy', 'Monza Circuit', '2025-09-07', 310.00, 6000),
('Monaco Grand Prix', 'Monaco', 'Circuit de Monaco', '2025-05-25', 650.75, 2000),
('British Grand Prix', 'United Kingdom', 'Silverstone Circuit', '2025-07-06', 320.00, 7500);
GO

PRINT 'SUCCESS: Sample data inserted into gps table.';
GO
