-- NexusStore BI: tablas DESTINO (limpias, con tipos y llaves).
-- Las tablas *_raw (datos sucios tal cual llegaron) las crea cargar_bd.py.
-- Tu trabajo: limpiar en Python y cargar el resultado en estas tablas.
-- Funciona en MySQL y en SQLite.

DROP TABLE IF EXISTS ventas;
DROP TABLE IF EXISTS clientes;
DROP TABLE IF EXISTS productos;

CREATE TABLE productos (
  id_producto VARCHAR(10) PRIMARY KEY,
  nombre      VARCHAR(100) NOT NULL,
  categoria   VARCHAR(50)  NOT NULL,
  costo       DECIMAL(10,2) NOT NULL,
  precio      DECIMAL(10,2) NOT NULL
);

CREATE TABLE clientes (
  id_cliente  VARCHAR(10) PRIMARY KEY,
  nombre      VARCHAR(120) NOT NULL,
  ciudad      VARCHAR(60),
  email       VARCHAR(120),
  fecha_alta  DATE
);

CREATE TABLE ventas (
  id_venta        VARCHAR(10) PRIMARY KEY,
  fecha           DATE NOT NULL,
  id_cliente      VARCHAR(10),
  id_producto     VARCHAR(10) NOT NULL,
  cantidad        INT NOT NULL,
  precio_unitario DECIMAL(10,2) NOT NULL,
  descuento       DECIMAL(4,2) NOT NULL DEFAULT 0,  -- fraccion: 0.10 = 10%
  canal           VARCHAR(20),
  FOREIGN KEY (id_cliente)  REFERENCES clientes(id_cliente),
  FOREIGN KEY (id_producto) REFERENCES productos(id_producto)
);
