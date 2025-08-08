CREATE DATABASE IF NOT EXISTS needs_db;
USE needs_db;

CREATE TABLE IF NOT EXISTS raw_notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    platform VARCHAR(20) NOT NULL,
    url VARCHAR(255) NOT NULL,
    title TEXT,
    body TEXT,
    publish_time DATETIME,
    search_keyword VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS need_notes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    raw_note_id INT,
    platform VARCHAR(20) NOT NULL,
    url VARCHAR(255) NOT NULL,
    title TEXT,
    body TEXT,
    publish_time DATETIME,
    search_keyword VARCHAR(100),
    need_type VARCHAR(50),
    person_tag VARCHAR(50),
    time_tag VARCHAR(50),
    space_tag VARCHAR(50),
    event_tag VARCHAR(50),
    emotion_tag VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (raw_note_id) REFERENCES raw_notes(id)
); 