CREATE DATABASE IF NOT EXISTS jobtrack
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE jobtrack;

CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    company VARCHAR(150) NOT NULL,
    role VARCHAR(150) NOT NULL,
    location VARCHAR(150),
    job_type VARCHAR(50) DEFAULT 'Full-time',
    job_url VARCHAR(500),
    status ENUM('Saved','Applied','Interview','Offer','Rejected') DEFAULT 'Saved',
    applied_date DATE NULL,
    interview_date DATE NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_applications_user FOREIGN KEY (user_id)
      REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_user_status (user_id, status)
);
