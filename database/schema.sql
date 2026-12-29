CREATE DATABASE IF NOT EXISTS civic_issue CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE civic_issue;

CREATE TABLE IF NOT EXISTS wards (
  id INT AUTO_INCREMENT PRIMARY KEY,
  municipality VARCHAR(100) NOT NULL,
  ward_no INT NOT NULL,
  name VARCHAR(100) NOT NULL,
  UNIQUE KEY uq_ward_municipality_no (municipality, ward_no)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS departments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  contact VARCHAR(100),
  is_active BOOLEAN NOT NULL DEFAULT TRUE
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(100) NOT NULL,
  email VARCHAR(120) NOT NULL UNIQUE,
  phone VARCHAR(20) UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('CITIZEN','OFFICER','STAFF','ADMIN') NOT NULL,
  ward_id INT NULL,
  department_id INT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_users_ward FOREIGN KEY (ward_id) REFERENCES wards(id),
  CONSTRAINT fk_users_department FOREIGN KEY (department_id) REFERENCES departments(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS issue_categories (
  id INT AUTO_INCREMENT PRIMARY KEY,
  name VARCHAR(100) NOT NULL UNIQUE,
  severity INT NOT NULL,
  department_id INT NULL,
  sla_hours INT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  CONSTRAINT ck_category_severity CHECK (severity BETWEEN 1 AND 3),
  CONSTRAINT fk_categories_department FOREIGN KEY (department_id) REFERENCES departments(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS civic_reports (
  id INT AUTO_INCREMENT PRIMARY KEY,
  ref_code VARCHAR(20) NOT NULL UNIQUE,
  citizen_id INT NOT NULL,
  category_id INT NOT NULL,
  ward_id INT NOT NULL,
  title VARCHAR(150) NOT NULL,
  description TEXT NOT NULL,
  latitude DECIMAL(9,6) NOT NULL,
  longitude DECIMAL(9,6) NOT NULL,
  address VARCHAR(255),
  status ENUM('SUBMITTED','UNDER_REVIEW','NEEDS_INFORMATION','ASSIGNED','IN_PROGRESS','ON_HOLD','RESOLVED','CLOSED','REJECTED','REOPENED') NOT NULL DEFAULT 'SUBMITTED',
  priority ENUM('LOW','MEDIUM','HIGH') NULL,
  suggested_priority ENUM('LOW','MEDIUM','HIGH') NULL,
  near_sensitive BOOLEAN NOT NULL DEFAULT FALSE,
  due_at DATETIME NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  resolved_at DATETIME NULL,
  CONSTRAINT fk_reports_citizen FOREIGN KEY (citizen_id) REFERENCES users(id),
  CONSTRAINT fk_reports_category FOREIGN KEY (category_id) REFERENCES issue_categories(id),
  CONSTRAINT fk_reports_ward FOREIGN KEY (ward_id) REFERENCES wards(id),
  INDEX idx_queue (ward_id, status, priority),
  INDEX idx_dup (category_id, created_at)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS report_attachments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  uploaded_by INT NOT NULL,
  file_path VARCHAR(255) NOT NULL,
  mime_type VARCHAR(100) NOT NULL,
  size_bytes INT NOT NULL,
  kind ENUM('BEFORE','AFTER') NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_attachments_report FOREIGN KEY (report_id) REFERENCES civic_reports(id),
  CONSTRAINT fk_attachments_user FOREIGN KEY (uploaded_by) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS report_assignments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  department_id INT NOT NULL,
  staff_id INT NULL,
  assigned_by INT NOT NULL,
  note TEXT,
  assigned_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  ended_at DATETIME NULL,
  CONSTRAINT fk_assignments_report FOREIGN KEY (report_id) REFERENCES civic_reports(id),
  CONSTRAINT fk_assignments_department FOREIGN KEY (department_id) REFERENCES departments(id),
  CONSTRAINT fk_assignments_staff FOREIGN KEY (staff_id) REFERENCES users(id),
  CONSTRAINT fk_assignments_by FOREIGN KEY (assigned_by) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS report_status_history (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  old_status VARCHAR(30) NOT NULL,
  new_status VARCHAR(30) NOT NULL,
  changed_by INT NOT NULL,
  remark TEXT,
  changed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_history_report FOREIGN KEY (report_id) REFERENCES civic_reports(id),
  CONSTRAINT fk_history_user FOREIGN KEY (changed_by) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS report_duplicates (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  matched_id INT NOT NULL,
  similarity DECIMAL(5,4),
  distance_m DECIMAL(9,2),
  decision ENUM('PENDING','CONFIRMED','DISMISSED') NULL,
  decided_by INT NULL,
  UNIQUE KEY uq_report_duplicate_pair (report_id, matched_id),
  CONSTRAINT fk_duplicates_report FOREIGN KEY (report_id) REFERENCES civic_reports(id),
  CONSTRAINT fk_duplicates_match FOREIGN KEY (matched_id) REFERENCES civic_reports(id),
  CONSTRAINT fk_duplicates_decider FOREIGN KEY (decided_by) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS report_supports (
  report_id INT NOT NULL,
  user_id INT NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (report_id, user_id),
  CONSTRAINT fk_supports_report FOREIGN KEY (report_id) REFERENCES civic_reports(id),
  CONSTRAINT fk_supports_user FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS notifications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  report_id INT NULL,
  message VARCHAR(255) NOT NULL,
  is_read BOOLEAN NOT NULL DEFAULT FALSE,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_notifications_user FOREIGN KEY (user_id) REFERENCES users(id),
  CONSTRAINT fk_notifications_report FOREIGN KEY (report_id) REFERENCES civic_reports(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS audit_logs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NULL,
  action VARCHAR(100) NOT NULL,
  entity VARCHAR(100) NOT NULL,
  entity_id INT NULL,
  details TEXT,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_audit_user FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS refresh_tokens (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  token_hash VARCHAR(255) NOT NULL UNIQUE,
  expires_at DATETIME NOT NULL,
  revoked_at DATETIME NULL,
  CONSTRAINT fk_refresh_user FOREIGN KEY (user_id) REFERENCES users(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS hotspots (
  id INT AUTO_INCREMENT PRIMARY KEY,
  center_lat DECIMAL(9,6) NOT NULL,
  center_lon DECIMAL(9,6) NOT NULL,
  report_count INT NOT NULL,
  top_category_id INT NULL,
  period_from DATETIME NOT NULL,
  period_to DATETIME NOT NULL,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_hotspots_category FOREIGN KEY (top_category_id) REFERENCES issue_categories(id)
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS report_feedback (
  id INT AUTO_INCREMENT PRIMARY KEY,
  report_id INT NOT NULL,
  citizen_id INT NOT NULL,
  rating INT NOT NULL,
  comment TEXT,
  created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  UNIQUE KEY uq_report_feedback (report_id, citizen_id),
  CONSTRAINT ck_feedback_rating CHECK (rating BETWEEN 1 AND 5),
  CONSTRAINT fk_feedback_report FOREIGN KEY (report_id) REFERENCES civic_reports(id),
  CONSTRAINT fk_feedback_citizen FOREIGN KEY (citizen_id) REFERENCES users(id)
) ENGINE=InnoDB;
