-- FoodShare Database Schema (MySQL 8.0+)
-- Database: foodshare

CREATE DATABASE IF NOT EXISTS `foodshare` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE `foodshare`;

-- 1. Users Table
CREATE TABLE IF NOT EXISTS `users` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `email` VARCHAR(150) NOT NULL UNIQUE,
    `password_hash` VARCHAR(256) NOT NULL,
    `role` ENUM('donor', 'ngo', 'admin') NOT NULL DEFAULT 'donor',
    `name` VARCHAR(150) NOT NULL,
    `phone` VARCHAR(20) DEFAULT NULL,
    `address` TEXT DEFAULT NULL,
    `city` VARCHAR(100) DEFAULT NULL,
    `state` VARCHAR(100) DEFAULT NULL,
    `is_active` BOOLEAN NOT NULL DEFAULT TRUE,
    `is_verified` BOOLEAN NOT NULL DEFAULT FALSE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    `profile_pic` VARCHAR(255) DEFAULT NULL,
    INDEX `idx_users_email` (`email`),
    INDEX `idx_users_role` (`role`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 2. Donor Profiles Table
CREATE TABLE IF NOT EXISTS `donor_profiles` (
    `user_id` INT PRIMARY KEY,
    `org_name` VARCHAR(200) DEFAULT NULL,
    `donor_type` ENUM('individual', 'restaurant', 'hotel', 'event', 'other') NOT NULL DEFAULT 'individual',
    CONSTRAINT `fk_donor_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 3. NGO Profiles Table
CREATE TABLE IF NOT EXISTS `ngo_profiles` (
    `user_id` INT PRIMARY KEY,
    `org_name` VARCHAR(200) NOT NULL,
    `reg_number` VARCHAR(100) UNIQUE DEFAULT NULL,
    `org_type` VARCHAR(100) DEFAULT NULL,
    `verification_doc` VARCHAR(255) DEFAULT NULL,
    `verification_status` ENUM('pending', 'verified', 'rejected') NOT NULL DEFAULT 'pending',
    `rejection_reason` TEXT DEFAULT NULL,
    `website` VARCHAR(255) DEFAULT NULL,
    `description` TEXT DEFAULT NULL,
    `verified_at` DATETIME DEFAULT NULL,
    CONSTRAINT `fk_ngo_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 4. Food Donations Table
CREATE TABLE IF NOT EXISTS `food_donations` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `donor_id` INT NOT NULL,
    `food_name` VARCHAR(200) NOT NULL,
    `category` ENUM('cooked', 'raw', 'packaged', 'beverages', 'other') NOT NULL DEFAULT 'other',
    `description` TEXT DEFAULT NULL,
    `quantity` FLOAT NOT NULL,
    `quantity_unit` VARCHAR(50) NOT NULL DEFAULT 'kg',
    `preparation_date` DATE DEFAULT NULL,
    `expiry_datetime` DATETIME DEFAULT NULL,
    `storage_conditions` VARCHAR(255) DEFAULT NULL,
    `pickup_deadline` DATETIME DEFAULT NULL,
    `pickup_location` TEXT DEFAULT NULL,
    `city` VARCHAR(100) DEFAULT NULL,
    `state` VARCHAR(100) DEFAULT NULL,
    `pincode` VARCHAR(10) DEFAULT NULL,
    `image_filename` VARCHAR(255) DEFAULT NULL,
    `status` ENUM('available', 'requested', 'approved', 'collected', 'cancelled', 'expired') NOT NULL DEFAULT 'available',
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_donation_donor` FOREIGN KEY (`donor_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    INDEX `idx_donation_status` (`status`),
    INDEX `idx_donation_city` (`city`),
    INDEX `idx_donation_category` (`category`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 5. Food Requests Table
CREATE TABLE IF NOT EXISTS `food_requests` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `food_id` INT NOT NULL,
    `ngo_id` INT NOT NULL,
    `quantity_requested` FLOAT NOT NULL,
    `pickup_date` DATE DEFAULT NULL,
    `pickup_time` TIME DEFAULT NULL,
    `notes` TEXT DEFAULT NULL,
    `status` ENUM('pending', 'approved', 'rejected', 'collected', 'cancelled') NOT NULL DEFAULT 'pending',
    `donor_response` TEXT DEFAULT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `updated_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT `fk_request_food` FOREIGN KEY (`food_id`) REFERENCES `food_donations` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_request_ngo` FOREIGN KEY (`ngo_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    INDEX `idx_request_status` (`status`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 6. Feedback Table
CREATE TABLE IF NOT EXISTS `feedbacks` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `request_id` INT NOT NULL UNIQUE,
    `ngo_id` INT DEFAULT NULL,
    `donor_id` INT DEFAULT NULL,
    `rating` INT NOT NULL,
    `comment` TEXT DEFAULT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_feedback_request` FOREIGN KEY (`request_id`) REFERENCES `food_requests` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_feedback_ngo` FOREIGN KEY (`ngo_id`) REFERENCES `users` (`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_feedback_donor` FOREIGN KEY (`donor_id`) REFERENCES `users` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 7. Notifications Table
CREATE TABLE IF NOT EXISTS `notifications` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `user_id` INT NOT NULL,
    `message` TEXT NOT NULL,
    `link` VARCHAR(255) DEFAULT NULL,
    `is_read` BOOLEAN NOT NULL DEFAULT FALSE,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT `fk_notification_user` FOREIGN KEY (`user_id`) REFERENCES `users` (`id`) ON DELETE CASCADE,
    INDEX `idx_notif_user` (`user_id`, `is_read`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- 8. Contact Messages Table
CREATE TABLE IF NOT EXISTS `contact_messages` (
    `id` INT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(150) NOT NULL,
    `email` VARCHAR(150) NOT NULL,
    `subject` VARCHAR(255) DEFAULT NULL,
    `message` TEXT NOT NULL,
    `created_at` DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    `is_replied` BOOLEAN NOT NULL DEFAULT FALSE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
