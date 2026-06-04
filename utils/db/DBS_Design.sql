
CREATE TABLE Nation(
Country VARCHAR(100),
Continent VARCHAR(100),
"Language" VARCHAR(100),
PRIMARY KEY (Country));

CREATE TABLE Artist(
ID INT, -- AUTO_INCREMENT,
"Name" VARCHAR(255),
Nationality VARCHAR(100),
Band Bool,
PRIMARY KEY (ID));

CREATE TABLE Album(
ID INT, -- auto_increment,
"Name" VARCHAR(255),
Label VARCHAR(255),
"Year" INT CHECK("Year" > 1920 AND "Year" < 2030),
PRIMARY KEY(ID));

CREATE TABLE Dates(
"Day" Date,
"Month" Int CHECK("Month" > 0 AND "Month" < 13),
"Year" Int CHECK("Year" > 1920 AND "Year" < 2030),
PRIMARY KEY("Day")
);


CREATE TABLE Song(
ID INT, -- AUTO_INCREMENT,
Title VARCHAR(255),
"Length" Int CHECK ("Length" > 0),
Artist int,
Album int,
"Language" VARCHAR(100),
Genre VARCHAR(100),
PRIMARY KEY (ID),
FOREIGN KEY(Album) REFERENCES Album(ID),
FOREIGN KEY(Artist) REFERENCES Artist(ID)
);

CREATE TABLE Facts(
SongID INT, -- muss hinzugefügt werden wegen PK / FK Issues
Title VARCHAR(100),
"Day" Date,
Amount Int CHECK(Amount > 0),
Users Int CHECK(Users > 0),
Nationality VARCHAR(100),
PRIMARY KEY (SongID, "Day", Nationality),
FOREIGN KEY (SongID) REFERENCES Song(ID),
FOREIGN KEY ("Day") REFERENCES Dates("Day"),
FOREIGN KEY (Nationality) REFERENCES Nation(Country)
);

-- Trigger um Title basierend auf SongID zu füllen
DELIMITER //
CREATE TRIGGER populate_title_in_facts
BEFORE INSERT ON Facts
FOR EACH ROW
BEGIN
    DECLARE song_title VARCHAR(255);
    SELECT Title INTO song_title FROM Song WHERE ID = NEW.SongID;
    SET NEW.Title = song_title;
END //
DELIMITER ;
