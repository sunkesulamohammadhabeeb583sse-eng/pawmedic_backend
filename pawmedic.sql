-- ============================================================
-- PawMedic Database Schema
-- MySQL / XAMPP Apache + MySQL
-- ============================================================

CREATE DATABASE IF NOT EXISTS pawmedic_db;
USE pawmedic_db;

-- ============================================================
-- 1. USERS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    age VARCHAR(10) DEFAULT NULL,
    gender VARCHAR(20) DEFAULT NULL,
    mobile VARCHAR(20) DEFAULT NULL,
    profile_image LONGBLOB DEFAULT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 2. OTP CODES TABLE (For Password Reset)
-- ============================================================
CREATE TABLE IF NOT EXISTS otp_codes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    otp_code VARCHAR(6) NOT NULL,
    email VARCHAR(150) NOT NULL,
    is_verified TINYINT(1) DEFAULT 0,
    expires_at TIMESTAMP NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 3. PETS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS pets (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    breed VARCHAR(100) DEFAULT NULL,
    age VARCHAR(50) DEFAULT NULL,
    gender VARCHAR(20) DEFAULT NULL,
    weight VARCHAR(50) DEFAULT NULL,
    pet_image LONGBLOB DEFAULT NULL,
    approval_status ENUM('Pending', 'Approved', 'Rejected', 'Under Review') DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 4. WEIGHT ENTRIES TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS weight_entries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    user_id INT NOT NULL,
    weight DECIMAL(10, 2) NOT NULL,
    date VARCHAR(20) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 5. VACCINATION ENTRIES TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS vaccination_entries (
    id INT AUTO_INCREMENT PRIMARY KEY,
    pet_id INT NOT NULL,
    user_id INT NOT NULL,
    name VARCHAR(150) NOT NULL,
    date VARCHAR(20) NOT NULL,
    status ENUM('upcoming', 'completed') DEFAULT 'upcoming',
    clinic_vet VARCHAR(150) DEFAULT NULL,
    veterinarian VARCHAR(150) DEFAULT NULL,
    clinic VARCHAR(150) DEFAULT NULL,
    batch_number VARCHAR(100) DEFAULT NULL,
    notes TEXT DEFAULT NULL,
    next_due_date VARCHAR(20) DEFAULT NULL,
    pet_name VARCHAR(100) DEFAULT NULL,
    overdue_days INT DEFAULT 0,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 6. DAILY CARE RECORDS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS daily_care_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    pet_id INT DEFAULT NULL,
    feeding_time VARCHAR(20) DEFAULT NULL,
    water_given TINYINT(1) DEFAULT 0,
    cleaning_done TINYINT(1) DEFAULT 0,
    medicine_given TINYINT(1) DEFAULT 0,
    record_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 7. ACTIVITY RECORDS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS activity_records (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    pet_id INT DEFAULT NULL,
    activity_level VARCHAR(20) DEFAULT NULL,
    walking_time VARCHAR(20) DEFAULT NULL,
    resting_time VARCHAR(20) DEFAULT NULL,
    behaviour_status VARCHAR(50) DEFAULT NULL,
    notes TEXT DEFAULT NULL,
    record_date DATE NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- 8. SCAN REPORTS TABLE
-- ============================================================
CREATE TABLE IF NOT EXISTS scan_reports (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    pet_id INT DEFAULT NULL,
    scan_title VARCHAR(200) NOT NULL,
    confidence VARCHAR(20) DEFAULT NULL,
    severity INT DEFAULT 0,
    symptoms TEXT DEFAULT NULL,
    scan_image LONGBLOB DEFAULT NULL,
    description TEXT DEFAULT NULL,
    treatment TEXT DEFAULT NULL,
    prevention TEXT DEFAULT NULL,
    scan_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (pet_id) REFERENCES pets(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- ============================================================
-- INDEXES for better query performance
-- ============================================================
CREATE INDEX idx_pets_user_id ON pets(user_id);
CREATE INDEX idx_weight_pet_id ON weight_entries(pet_id);
CREATE INDEX idx_vaccination_pet_id ON vaccination_entries(pet_id);
CREATE INDEX idx_daily_care_user_id ON daily_care_records(user_id);
CREATE INDEX idx_activity_user_id ON activity_records(user_id);
CREATE INDEX idx_scan_user_id ON scan_reports(user_id);
CREATE INDEX idx_otp_user_id ON otp_codes(user_id);
CREATE INDEX idx_otp_email ON otp_codes(email);
