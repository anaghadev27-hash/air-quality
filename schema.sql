CREATE DATABASE IF NOT EXISTS air_quality;
USE air_quality;
CREATE TABLE IF NOT EXISTS readings (
  city VARCHAR(50) NOT NULL,
  time DATETIME NOT NULL,  -- UTC
  pm10 FLOAT, pm2_5 FLOAT, nitrogen_dioxide FLOAT, ozone FLOAT,
  PRIMARY KEY (city, time)
);
