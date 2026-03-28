CREATE DATABASE fitness_db;

USE fitness_db;

CREATE TABLE fitness_data (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50),
    date DATE,
    steps INT,
    calories INT,
    heart_rate INT,
    sleep FLOAT
);

CREATE TABLE users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50),
    password VARCHAR(50)
);