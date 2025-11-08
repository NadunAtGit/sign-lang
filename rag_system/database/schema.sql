-- Players table
CREATE TABLE players (
    player_id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL,
    age INTEGER,
    disability_type TEXT,
    learning_style TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    last_active DATETIME
);

-- Signs knowledge base
CREATE TABLE signs (
    sign_id INTEGER PRIMARY KEY,
    sign_name TEXT NOT NULL,
    category TEXT,
    difficulty_level INTEGER,
    hand_shape TEXT,
    movement_type TEXT,
    body_part_involved TEXT,
    cognitive_load INTEGER,
    motor_complexity INTEGER,
    prerequisites TEXT,  -- store JSON as TEXT
    description TEXT,
    video_path TEXT,
    image_path TEXT,
    CHECK (difficulty_level BETWEEN 1 AND 5),
    CHECK (cognitive_load BETWEEN 1 AND 5),
    CHECK (motor_complexity BETWEEN 1 AND 5)
);

-- Learning sequences
CREATE TABLE learning_sequences (
    sequence_id INTEGER PRIMARY KEY,
    sequence_name TEXT,
    target_age_min INTEGER,
    target_age_max INTEGER,
    disability_type TEXT,
    description TEXT,
    signs_order TEXT,  -- store JSON as TEXT
    rationale TEXT
);

-- Player progress tracking
CREATE TABLE player_progress (
    progress_id INTEGER PRIMARY KEY,
    player_id INTEGER,
    sign_id INTEGER,
    attempts INTEGER DEFAULT 0,
    successful_attempts INTEGER DEFAULT 0,
    accuracy_rate REAL,
    avg_completion_time REAL,
    last_practiced DATETIME,
    mastery_level INTEGER,
    confidence_score REAL,
    UNIQUE (player_id, sign_id),
    CHECK (mastery_level BETWEEN 0 AND 5),
    FOREIGN KEY (player_id) REFERENCES players(player_id),
    FOREIGN KEY (sign_id) REFERENCES signs(sign_id)
);

-- Practice sessions
CREATE TABLE practice_sessions (
    session_id INTEGER PRIMARY KEY,
    player_id INTEGER,
    sign_id INTEGER,
    session_start DATETIME,
    session_end DATETIME,
    accuracy REAL,
    hand_detection_confidence REAL,
    gesture_completion_time REAL,
    errors_made TEXT,  -- store JSON as TEXT
    feedback_given TEXT,
    emotion_detected TEXT,
    FOREIGN KEY (player_id) REFERENCES players(player_id),
    FOREIGN KEY (sign_id) REFERENCES signs(sign_id)
);

-- Therapy recommendations
CREATE TABLE therapy_recommendations (
    recommendation_id INTEGER PRIMARY KEY,
    player_id INTEGER,
    recommended_sign_id INTEGER,
    recommendation_type TEXT,
    reasoning TEXT,
    priority_score REAL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    completed INTEGER DEFAULT 0,  -- 0 = False, 1 = True
    FOREIGN KEY (player_id) REFERENCES players(player_id),
    FOREIGN KEY (recommended_sign_id) REFERENCES signs(sign_id)
);

-- Therapy strategies
CREATE TABLE therapy_strategies (
    strategy_id INTEGER PRIMARY KEY,
    strategy_name TEXT,
    applicable_scenarios TEXT,  -- store JSON as TEXT
    signs_applicable TEXT,      -- store JSON as TEXT
    age_range TEXT,
    disability_types TEXT,      -- store JSON as TEXT
    implementation_guide TEXT,
    expected_outcomes TEXT,
    research_basis TEXT
);

-- Learning challenges
CREATE TABLE learning_challenges (
    challenge_id INTEGER PRIMARY KEY,
    challenge_name TEXT,
    description TEXT,
    common_signs_affected TEXT,  -- store JSON as TEXT
    therapeutic_approach TEXT,
    exercise_modifications TEXT,
    success_indicators TEXT
);

-- Indexes
CREATE INDEX idx_player_progress ON player_progress (player_id, mastery_level);
CREATE INDEX idx_signs_difficulty ON signs (difficulty_level, category);
CREATE INDEX idx_sessions_player ON practice_sessions (player_id, session_start);
CREATE INDEX idx_recommendations_player ON therapy_recommendations (player_id, completed);
