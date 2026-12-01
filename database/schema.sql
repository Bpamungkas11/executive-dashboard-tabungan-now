USE dhsd_tabnow;


-- 1. DIMENSI TANGGAL
CREATE TABLE dim_date (
    Date_ID INT NOT NULL,
    Tanggal DATE NOT NULL,
    Hari INT NOT NULL,
    Bulan VARCHAR(20) NOT NULL,
    Tahun SMALLINT NOT NULL,

    PRIMARY KEY (Date_ID),
    UNIQUE KEY uq_dim_date_tanggal (Tanggal)
) ENGINE=InnoDB;

-- 2. DIMENSI CAMPAIGN
CREATE TABLE dim_campaign (
    Campaign_ID INT NOT NULL AUTO_INCREMENT,
    Nama_Campaign VARCHAR(255) NOT NULL,

    PRIMARY KEY (Campaign_ID),
    UNIQUE KEY uq_dim_campaign_nama (Nama_Campaign)
) ENGINE=InnoDB;

-- 3. DIMENSI MEDIA
CREATE TABLE dim_media (
    Media_ID INT NOT NULL AUTO_INCREMENT,
    Nama_Media VARCHAR(255) NOT NULL,

    PRIMARY KEY (Media_ID),
    UNIQUE KEY uq_dim_media_nama (Nama_Media)
) ENGINE=InnoDB;

-- 4. TABEL FAKTA PEMBUKAAN
CREATE TABLE fact_pembukaan (
    Opening_ID BIGINT NOT NULL AUTO_INCREMENT,
    Date_ID INT NOT NULL,
    Campaign_ID INT NOT NULL,
    Media_ID INT NOT NULL,
    NIK VARCHAR(50),
    Acc_Number VARCHAR(50),

    PRIMARY KEY (Opening_ID),

    INDEX idx_fact_date (Date_ID),
    INDEX idx_fact_campaign (Campaign_ID),
    INDEX idx_fact_media (Media_ID),

    CONSTRAINT fk_fact_date
        FOREIGN KEY (Date_ID)
        REFERENCES dim_date(Date_ID),

    CONSTRAINT fk_fact_campaign
        FOREIGN KEY (Campaign_ID)
        REFERENCES dim_campaign(Campaign_ID),

    CONSTRAINT fk_fact_media
        FOREIGN KEY (Media_ID)
        REFERENCES dim_media(Media_ID)

) ENGINE=InnoDB;