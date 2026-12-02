CREATE DATABASE IF NOT EXISTS talentmatch CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE talentmatch;

CREATE TABLE users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(120) NOT NULL,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('candidate','recruiter','admin') NOT NULL DEFAULT 'candidate',
  company VARCHAR(180),
  status ENUM('active','pending','blocked') NOT NULL DEFAULT 'active',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE jobs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  recruiter_id INT NOT NULL,
  title VARCHAR(180) NOT NULL,
  company VARCHAR(180) NOT NULL,
  location VARCHAR(180) NOT NULL,
  workplace VARCHAR(30) NOT NULL,
  type VARCHAR(30) NOT NULL,
  salary VARCHAR(100) NOT NULL,
  experience VARCHAR(100) NOT NULL,
  description TEXT NOT NULL,
  skills_json JSON NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'Active',
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (recruiter_id) REFERENCES users(id)
);

CREATE TABLE resumes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  stored_name VARCHAR(255) NOT NULL,
  skills_json JSON NOT NULL,
  experience VARCHAR(120) NOT NULL,
  summary TEXT NOT NULL,
  extracted_text LONGTEXT NOT NULL,
  uploaded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id)
);

CREATE TABLE applications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  candidate_id INT NOT NULL,
  job_id INT NOT NULL,
  status VARCHAR(30) NOT NULL DEFAULT 'Applied',
  match_score FLOAT NOT NULL DEFAULT 0,
  applied_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_candidate_job (candidate_id, job_id),
  FOREIGN KEY (candidate_id) REFERENCES users(id),
  FOREIGN KEY (job_id) REFERENCES jobs(id)
);
