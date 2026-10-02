-- Task 5: User Identity & Activity Logging

-- Users Table
CREATE TABLE Users (
    user_id VARCHAR(50) PRIMARY KEY,
    username VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL,
    role VARCHAR(50) NOT NULL
);

-- Activity Logs Table
CREATE TABLE Activity_Logs (
    log_id INT PRIMARY KEY,
    user_id VARCHAR(50) NOT NULL,
    timestamp DATETIME NOT NULL,
    action VARCHAR(100) NOT NULL,
    classification VARCHAR(50),
    status VARCHAR(50),

    FOREIGN KEY (user_id)
        REFERENCES Users(user_id)
);