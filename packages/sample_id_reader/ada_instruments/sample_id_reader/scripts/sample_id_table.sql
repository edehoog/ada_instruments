CREATE TABLE samples (
    id INT PRIMARY KEY,
    duplicate INT,
    created TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    path VARCHAR(255) NOT NULL,
    FOREIGN KEY (duplicate) REFERENCES samples(id)
);