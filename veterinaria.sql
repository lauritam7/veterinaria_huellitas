CREATE DATABASE veterinaria_huellitas; 
USE veterinaria_huellitas; 
 
CREATE TABLE duenos ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    nombre VARCHAR(100) NOT NULL, 
    apellido VARCHAR(100) NOT NULL, 
    telefono VARCHAR(20), 
    email VARCHAR(100) UNIQUE, 
    CONSTRAINT chk_email CHECK (email LIKE '%@%.%') 
) ENGINE=InnoDB; 
 
CREATE TABLE mascotas ( 
    id INT AUTO_INCREMENT PRIMARY KEY, 
    nombre VARCHAR(100) NOT NULL, 
    especie ENUM('perro', 'gato', 'ave', 'otro') NOT NULL, 
    edad INT CHECK (edad >= 0 AND edad <= 30), 
    peso DECIMAL(5,2) CHECK (peso > 0 AND peso <= 200), 
    id_dueno INT NOT NULL, 
    FOREIGN KEY (id_dueno) REFERENCES duenos(id) ON DELETE CASCADE, 
    INDEX idx_especie (especie) 
) ENGINE=InnoDB; 
 -- Datos de prueba 
INSERT INTO duenos (nombre, apellido, telefono, email) VALUES 
('Juan', 'Pérez', '351-1234567', 'juan@email.com'), 
('María', 'González', '351-7654321', 'maria@email.com'); 
 
INSERT INTO mascotas (nombre, especie, edad, peso, id_dueno) VALUES 
('Max', 'perro', 5, 25.50, 1), 
('Luna', 'gato', 3, 4.20, 2); 