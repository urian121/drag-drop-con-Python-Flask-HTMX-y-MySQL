CREATE TABLE IF NOT EXISTS items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    valor INT NOT NULL,
    columna VARCHAR(50) DEFAULT 'pendiente',
    orden INT DEFAULT 0
);
