CREATE DATABASE student_skills_exchange;
USE student_skills_exchange;


CREATE TABLE students (
    student_id INT AUTO_INCREMENT PRIMARY KEY,
    student_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    phone VARCHAR(15),
    department VARCHAR(100),
    semester INT,
    coins INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE skills (
    skill_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    skill_name VARCHAR(100) NOT NULL,
    skill_description TEXT,
    skill_level VARCHAR(30),
    skill_type VARCHAR(30),
    FOREIGN KEY (student_id)
    REFERENCES students(student_id)
);
CREATE TABLE exchange_requests (
    request_id INT AUTO_INCREMENT PRIMARY KEY,
    sender_id INT NOT NULL,
    receiver_id INT NOT NULL,
    skill_id INT NOT NULL,
    request_status VARCHAR(30) DEFAULT 'Pending',
    request_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (sender_id) REFERENCES students(student_id),
    FOREIGN KEY (receiver_id) REFERENCES students(student_id),
    FOREIGN KEY (skill_id) REFERENCES skills(skill_id)
);

CREATE TABLE coins (
    coin_id INT AUTO_INCREMENT PRIMARY KEY,
    student_id INT NOT NULL,
    total_coins INT DEFAULT 0,
    transaction_type VARCHAR(30),
    transaction_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (student_id)
    REFERENCES students(student_id)
);

CREATE TABLE ratings (
    rating_id INT AUTO_INCREMENT PRIMARY KEY,
    request_id INT NOT NULL,
    reviewer_id INT NOT NULL,
    reviewed_student_id INT NOT NULL,
    rating INT NOT NULL,
    review TEXT,
    FOREIGN KEY (request_id) REFERENCES exchange_requests(request_id),
    FOREIGN KEY (reviewer_id) REFERENCES students(student_id),
    FOREIGN KEY (reviewed_student_id) REFERENCES students(student_id)
);


SHOW TABLES;
DESCRIBE students;
DESCRIBE skills;
DESCRIBE exchange_requests;
DESCRIBE coins;
DESCRIBE ratings;

USE student_skills_exchange;
SHOW TABLES;

SELECT * FROM students;

