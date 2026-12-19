CREATE DATABASE IF NOT EXISTS job3_books
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE job3_books;

CREATE TABLE IF NOT EXISTS users (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(80) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS books (
    id INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    description TEXT NOT NULL,
    page_count INT NOT NULL,
    author VARCHAR(200) NOT NULL,
    quantity INT NOT NULL,
    added_by INT UNSIGNED NOT NULL,
    CONSTRAINT books_valid_page_count CHECK (page_count > 0),
    CONSTRAINT books_valid_quantity CHECK (quantity >= 0),
    CONSTRAINT books_added_by_fk FOREIGN KEY (added_by) REFERENCES users(id)
) ENGINE=InnoDB;
