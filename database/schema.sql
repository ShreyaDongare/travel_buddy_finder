-- ================================================================
--  Travel Buddy Finder - database schema (13 tables, 3NF)
--  Run:  mysql -u root -p < database/schema.sql
-- ================================================================
CREATE DATABASE IF NOT EXISTS tbf_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE tbf_db;

-- 1. USERS --------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id             INT AUTO_INCREMENT PRIMARY KEY,
    full_name      VARCHAR(120) NOT NULL,
    username       VARCHAR(60)  NOT NULL UNIQUE,
    email          VARCHAR(180) NOT NULL UNIQUE,
    password_hash  VARCHAR(255) NOT NULL,
    age            TINYINT UNSIGNED,
    gender         ENUM('Male','Female','Non-binary','Prefer not to say'),
    phone          VARCHAR(25),
    country        VARCHAR(80),
    city           VARCHAR(80),
    profile_photo  VARCHAR(300),
    bio            TEXT,
    verified       TINYINT(1) DEFAULT 0,
    is_active      TINYINT(1) DEFAULT 1,
    last_login     DATETIME,
    created_at     DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at     DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

-- 2. TRAVEL PROFILES ---------------------------------------------
CREATE TABLE IF NOT EXISTS travel_profiles (
    id                   INT AUTO_INCREMENT PRIMARY KEY,
    user_id              INT NOT NULL UNIQUE,
    destination_country  VARCHAR(100),
    destination_city     VARCHAR(120),
    destination_region   VARCHAR(120),
    travel_date_from     DATE,
    travel_date_to       DATE,
    flexibility_days     TINYINT DEFAULT 0,
    budget_min           DECIMAL(10,2) DEFAULT 0,
    budget_max           DECIMAL(10,2) DEFAULT 0,
    budget_currency      VARCHAR(5) DEFAULT 'USD',
    travel_style         ENUM('adventure','cultural','leisure','backpacking','luxury','spiritual','eco','workation'),
    accommodation_pref   ENUM('hostel','hotel','airbnb','camping','resort','guesthouse','any'),
    transport_pref       VARCHAR(200),
    group_size_min       TINYINT DEFAULT 1,
    group_size_max       TINYINT DEFAULT 4,
    travel_pace          ENUM('slow','moderate','fast'),
    diet_pref            ENUM('any','vegetarian','vegan','halal','kosher','gluten_free'),
    smoking_pref         ENUM('no','yes','occasionally'),
    alcohol_pref         ENUM('no','yes','occasionally'),
    experience_level     ENUM('beginner','intermediate','expert'),
    languages_spoken     VARCHAR(300),
    pet_friendly         TINYINT(1) DEFAULT 0,
    child_friendly       TINYINT(1) DEFAULT 0,
    disability_friendly  TINYINT(1) DEFAULT 0,
    night_owl            TINYINT(1) DEFAULT 0,
    early_bird           TINYINT(1) DEFAULT 0,
    instagram_handle     VARCHAR(100),
    trip_purpose         ENUM('vacation','workation','work','study','medical','spiritual','volunteer','other'),
    visa_status          VARCHAR(80),
    profile_visible      TINYINT(1) DEFAULT 1,
    ai_summary           TEXT,
    ai_match_vector      JSON,
    created_at           DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at           DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    INDEX idx_destination (destination_city, destination_country),
    INDEX idx_dates (travel_date_from, travel_date_to)
);

-- 3. INTERESTS ----------------------------------------------------
CREATE TABLE IF NOT EXISTS interest_categories (
    id    INT AUTO_INCREMENT PRIMARY KEY,
    name  VARCHAR(60) NOT NULL,
    icon  VARCHAR(10),
    color VARCHAR(20)
);

CREATE TABLE IF NOT EXISTS user_interests (
    user_id   INT NOT NULL,
    interest  VARCHAR(80) NOT NULL,
    strength  TINYINT DEFAULT 5 COMMENT '1-10 interest strength',
    PRIMARY KEY (user_id, interest),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 4. BUDDY REQUESTS ----------------------------------------------
CREATE TABLE IF NOT EXISTS buddy_requests (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    sender_id       INT NOT NULL,
    receiver_id     INT NOT NULL,
    status          ENUM('pending','accepted','declined','withdrawn') DEFAULT 'pending',
    message         TEXT,
    ai_intro        TEXT COMMENT 'AI-generated personalised intro',
    match_score     FLOAT,
    match_breakdown JSON,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    UNIQUE KEY uniq_request (sender_id, receiver_id),
    FOREIGN KEY (sender_id)   REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (receiver_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 5. CONVERSATIONS & MESSAGES ------------------------------------
CREATE TABLE IF NOT EXISTS conversations (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user1_id   INT NOT NULL,
    user2_id   INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uniq_conv (user1_id, user2_id),
    FOREIGN KEY (user1_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (user2_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS messages (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    conversation_id INT NOT NULL,
    sender_id       INT NOT NULL,
    content         TEXT NOT NULL,
    is_ai_generated TINYINT(1) DEFAULT 0,
    read_at         DATETIME,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
    FOREIGN KEY (sender_id)       REFERENCES users(id) ON DELETE CASCADE
);

-- 6. REVIEWS ------------------------------------------------------
CREATE TABLE IF NOT EXISTS buddy_reviews (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    reviewer_id   INT NOT NULL,
    reviewee_id   INT NOT NULL,
    rating        TINYINT NOT NULL,
    reliability   TINYINT,
    communication TINYINT,
    fun_factor    TINYINT,
    review_text   TEXT,
    created_at    DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uniq_review (reviewer_id, reviewee_id),
    CONSTRAINT chk_rating CHECK (rating BETWEEN 1 AND 5),
    FOREIGN KEY (reviewer_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (reviewee_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 7. AI INTERACTION LOG (for analysis) ---------------------------
CREATE TABLE IF NOT EXISTS ai_interactions (
    id               INT AUTO_INCREMENT PRIMARY KEY,
    user_id          INT,
    interaction_type ENUM('profile_summary','trip_advice','icebreaker','match_explain','itinerary','chat_assist') NOT NULL,
    prompt_text      TEXT,
    response_text    TEXT,
    model_used       VARCHAR(60),
    tokens_used      INT,
    duration_ms      INT,
    created_at       DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 8. ITINERARIES --------------------------------------------------
CREATE TABLE IF NOT EXISTS itineraries (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    created_by      INT NOT NULL,
    trip_profile_id INT,
    title           VARCHAR(200),
    destination     VARCHAR(200),
    days            TINYINT,
    content         LONGTEXT,
    is_ai_generated TINYINT(1) DEFAULT 1,
    is_public       TINYINT(1) DEFAULT 0,
    likes           INT DEFAULT 0,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (created_by)      REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (trip_profile_id) REFERENCES travel_profiles(id) ON DELETE SET NULL
);

-- 9. NOTIFICATIONS ------------------------------------------------
CREATE TABLE IF NOT EXISTS notifications (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    user_id    INT NOT NULL,
    type       ENUM('new_match','request_received','request_accepted','new_message','review_received','system') NOT NULL,
    title      VARCHAR(200),
    body       TEXT,
    link       VARCHAR(300),
    is_read    TINYINT(1) DEFAULT 0,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 10. SAVED PROFILES ---------------------------------------------
CREATE TABLE IF NOT EXISTS saved_profiles (
    user_id    INT NOT NULL,
    saved_id   INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (user_id, saved_id),
    FOREIGN KEY (user_id)  REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (saved_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 11. DESTINATIONS MASTER ----------------------------------------
CREATE TABLE IF NOT EXISTS destinations (
    id         INT AUTO_INCREMENT PRIMARY KEY,
    country    VARCHAR(100) NOT NULL,
    city       VARCHAR(120),
    region     VARCHAR(120),
    continent  VARCHAR(60),
    latitude   DECIMAL(9,6),
    longitude  DECIMAL(9,6),
    visa_ease  ENUM('easy','moderate','hard','restricted'),
    popularity INT DEFAULT 0,
    image_url  VARCHAR(300)
);

-- 12. SAFETY: REPORTS & BLOCKS -----------------------------------
CREATE TABLE IF NOT EXISTS user_reports (
    id          INT AUTO_INCREMENT PRIMARY KEY,
    reporter_id INT NOT NULL,
    reported_id INT NOT NULL,
    reason      ENUM('spam','fake_profile','harassment','inappropriate','scam','other'),
    description TEXT,
    status      ENUM('pending','reviewed','resolved') DEFAULT 'pending',
    created_at  DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (reporter_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (reported_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS user_blocks (
    blocker_id INT NOT NULL,
    blocked_id INT NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    PRIMARY KEY (blocker_id, blocked_id),
    FOREIGN KEY (blocker_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (blocked_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 13. MATCH HISTORY (analytics) ----------------------------------
CREATE TABLE IF NOT EXISTS match_history (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    user_id         INT NOT NULL,
    matched_user_id INT NOT NULL,
    score           FLOAT,
    score_breakdown JSON,
    viewed          TINYINT(1) DEFAULT 0,
    created_at      DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id)         REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (matched_user_id) REFERENCES users(id) ON DELETE CASCADE
);
