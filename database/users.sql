
USE dhsd_tabnow;

CREATE TABLE IF NOT EXISTS users (
    User_ID INT NOT NULL AUTO_INCREMENT,
    Username VARCHAR(100) NOT NULL,
    Password_Hash VARCHAR(255) NOT NULL,
    Role ENUM('Admin', 'Manager', 'Staff') NOT NULL,
    Is_Active TINYINT(1) NOT NULL DEFAULT 1,
    Created_At TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (User_ID),
    UNIQUE KEY uq_users_username (Username)

) ENGINE=InnoDB;