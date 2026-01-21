-- ============================================
-- АВТОЗАПЧАСТИ: СОЗДАНИЕ БАЗЫ ДАННЫХ И ТАБЛИЦ
-- ============================================

-- 1. СОЗДАНИЕ БАЗЫ ДАННЫХ
DROP DATABASE IF EXISTS auto_parts_db;
CREATE DATABASE auto_parts_db;
USE auto_parts_db;

-- 2. СОЗДАНИЕ ТАБЛИЦЫ ПОСТАВЩИКОВ
CREATE TABLE suppliers (
    supplier_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    contact_person VARCHAR(100),
    phone VARCHAR(20),
    email VARCHAR(100),
    address TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 3. СОЗДАНИЕ ТАБЛИЦЫ КАТЕГОРИЙ
CREATE TABLE categories (
    category_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 4. СОЗДАНИЕ ТАБЛИЦЫ АВТОМОБИЛЕЙ
CREATE TABLE cars (
    car_id INT AUTO_INCREMENT PRIMARY KEY,
    brand VARCHAR(50) NOT NULL,
    model VARCHAR(50) NOT NULL,
    year_from INT,
    year_to INT,
    engine_type VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY unique_car (brand, model, year_from, engine_type)
);

-- 5. СОЗДАНИЕ ТАБЛИЦЫ ЗАПЧАСТЕЙ
CREATE TABLE parts (
    part_id INT AUTO_INCREMENT PRIMARY KEY,
    part_number VARCHAR(50) NOT NULL UNIQUE,
    name VARCHAR(200) NOT NULL,
    description TEXT,
    category_id INT,
    car_id INT,
    supplier_id INT,
    price DECIMAL(10, 2) NOT NULL,
    cost_price DECIMAL(10, 2),
    quantity INT DEFAULT 0,
    min_quantity INT DEFAULT 5,
    location VARCHAR(100),
    weight_kg DECIMAL(6, 3),
    dimensions VARCHAR(50),
    compatibility_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    
    FOREIGN KEY (category_id) REFERENCES categories(category_id) ON DELETE SET NULL,
    FOREIGN KEY (car_id) REFERENCES cars(car_id) ON DELETE SET NULL,
    FOREIGN KEY (supplier_id) REFERENCES suppliers(supplier_id) ON DELETE SET NULL,
    
    CHECK (price >= 0),
    CHECK (cost_price >= 0),
    CHECK (quantity >= 0),
    CHECK (min_quantity >= 0)
);

-- 6. СОЗДАНИЕ ТАБЛИЦЫ ЗАКАЗОВ/ПРОДАЖ
CREATE TABLE orders (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    part_id INT NOT NULL,
    order_type ENUM('purchase', 'sale') NOT NULL,
    quantity INT NOT NULL,
    unit_price DECIMAL(10, 2) NOT NULL,
    total_price DECIMAL(10, 2) NOT NULL,
    client_name VARCHAR(100),
    client_phone VARCHAR(20),
    order_date DATE NOT NULL,
    status ENUM('pending', 'completed', 'cancelled') DEFAULT 'pending',
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (part_id) REFERENCES parts(part_id) ON DELETE CASCADE,
    
    CHECK (quantity > 0),
    CHECK (unit_price >= 0),
    CHECK (total_price >= 0)
);

-- 7. СОЗДАНИЕ ИНДЕКСОВ
CREATE INDEX idx_parts_part_number ON parts(part_number);
CREATE INDEX idx_parts_name ON parts(name);
CREATE INDEX idx_parts_category ON parts(category_id);
CREATE INDEX idx_parts_car ON parts(car_id);
CREATE INDEX idx_parts_supplier ON parts(supplier_id);
CREATE INDEX idx_parts_quantity ON parts(quantity);
CREATE INDEX idx_orders_part ON orders(part_id);
CREATE INDEX idx_orders_date ON orders(order_date);
CREATE INDEX idx_orders_status ON orders(status);

-- 8. ВСТАВКА ТЕСТОВЫХ ДАННЫХ

-- Поставщики
INSERT INTO suppliers (name, contact_person, phone, email, address) VALUES
('Автодеталь Трейд', 'Иванов Петр', '+7 (495) 123-45-67', 'info@avtodetal.ru', 'Москва, ул. Автозаводская, 15'),
('Европартс', 'Сидорова Анна', '+7 (812) 987-65-43', 'sales@europarts.spb.ru', 'Санкт-Петербург, пр. Энтузиастов, 42'),
('Японские автозапчасти', 'Танака Кен', '+7 (423) 555-33-22', 'japanparts@vladivostok.ru', 'Владивосток, ул. Японская, 8'),
('Немецкий автокомплект', 'Мюллер Ганс', '+7 (351) 777-88-99', 'germanauto@chel.ru', 'Челябинск, пр. Ленина, 100');

-- Категории
INSERT INTO categories (name, description) VALUES
('Двигатель', 'Детали двигателя: поршни, кольца, валы, ГБЦ и т.д.'),
('Трансмиссия', 'Коробки передач, сцепления, карданные валы'),
('Ходовая часть', 'Амортизаторы, пружины, рычаги, сайлентблоки'),
('Тормозная система', 'Тормозные диски, колодки, суппорты, барабаны'),
('Электрика', 'Стартеры, генераторы, проводка, датчики'),
('Кузовные детали', 'Крылья, двери, капоты, бампера'),
('Фильтры и масла', 'Масляные, воздушные, топливные фильтры, масла'),
('Система охлаждения', 'Радиаторы, помпы, термостаты, патрубки');

-- Автомобили
INSERT INTO cars (brand, model, year_from, year_to, engine_type) VALUES
('Toyota', 'Camry', 2012, 2017, '2.5L 4-cylinder'),
('Toyota', 'Camry', 2018, 2023, '2.5L Hybrid'),
('Volkswagen', 'Golf', 2013, 2020, '1.4L TSI'),
('Volkswagen', 'Passat', 2015, 2022, '2.0L TDI'),
('LADA', 'Vesta', 2015, 2023, '1.6L 16V'),
('LADA', 'Granta', 2011, 2023, '1.6L 8V'),
('BMW', '3 Series', 2019, 2023, '2.0L Turbo'),
('Hyundai', 'Solaris', 2014, 2020, '1.6L MPI');

-- Запчасти
INSERT INTO parts (part_number, name, description, category_id, car_id, supplier_id, price, cost_price, quantity, min_quantity, location, weight_kg) VALUES
('T-CAM-001', 'Тормозной диск Toyota Camry', 'Передний тормозной диск, диаметр 296мм', 4, 1, 1, 4500.00, 3200.00, 12, 5, 'Секция A-1', 8.5),
('T-CAM-002', 'Тормозная колодка Toyota Camry', 'Комплект передних тормозных колодок', 4, 1, 1, 2800.00, 1900.00, 25, 10, 'Секция A-1', 2.3),
('VW-GLF-001', 'Воздушный фильтр VW Golf', 'Воздушный фильтр салона с угольным элементом', 7, 3, 2, 1200.00, 800.00, 18, 8, 'Секция B-2', 0.5),
('VW-PST-001', 'Сцепление VW Passat', 'Комплект сцепления (корзина+диск+выжимной)', 2, 4, 2, 18500.00, 14500.00, 3, 2, 'Секция C-3', 12.8),
('LADA-VST-001', 'Амортизатор LADA Vesta', 'Передний амортизатор левый', 3, 5, 1, 3200.00, 2200.00, 15, 6, 'Секция D-4', 4.2),
('LADA-GRT-001', 'Генератор LADA Granta', 'Генератор 115А, с регулятором', 5, 6, 1, 7500.00, 5200.00, 7, 3, 'Секция E-5', 6.7),
('BMW-3S-001', 'Свеча зажигания BMW 3 Series', 'Иридиевая свеча зажигания', 1, 7, 4, 850.00, 550.00, 48, 20, 'Секция F-6', 0.1),
('HYN-SOL-001', 'Ремень ГРМ Hyundai Solaris', 'Ремень ГРМ с роликами', 1, 8, 3, 4200.00, 2900.00, 9, 4, 'Секция G-7', 1.8),
('T-CAM-003', 'Масляный фильтр Toyota Camry', 'Масляный фильтр высокого качества', 7, 1, 1, 650.00, 400.00, 35, 15, 'Секция A-1', 0.3),
('VW-GLF-002', 'Аккумулятор VW Golf', 'Аккумулятор 60Ач, обратной полярности', 5, 3, 2, 5200.00, 3800.00, 6, 3, 'Секция B-2', 14.5);

-- Заказы/Продажи
INSERT INTO orders (part_id, order_type, quantity, unit_price, total_price, client_name, client_phone, order_date, status) VALUES
(1, 'sale', 2, 4500.00, 9000.00, 'ООО "Автосервис Плюс"', '+7 (916) 123-45-67', '2024-01-15', 'completed'),
(3, 'sale', 1, 1200.00, 1200.00, 'Иванов А.С.', '+7 (925) 987-65-43', '2024-01-16', 'completed'),
(5, 'purchase', 10, 2200.00, 22000.00, NULL, NULL, '2024-01-10', 'completed'),
(2, 'sale', 4, 2800.00, 11200.00, 'СТО "На колесах"', '+7 (495) 444-55-66', '2024-01-17', 'pending'),
(7, 'purchase', 50, 550.00, 27500.00, NULL, NULL, '2024-01-12', 'completed');

-- 9. СОЗДАНИЕ ВЬЮХ (VIEWS)

-- Вьюха для просмотра детальной информации о запчастях
CREATE VIEW parts_details AS
SELECT 
    p.part_id,
    p.part_number,
    p.name AS part_name,
    p.description,
    c.name AS category,
    CONCAT(car.brand, ' ', car.model, ' ', car.engine_type) AS car_info,
    s.name AS supplier,
    p.price,
    p.cost_price,
    ROUND((p.price - p.cost_price) / p.cost_price * 100, 2) AS margin_percent,
    p.quantity,
    p.min_quantity,
    CASE 
        WHEN p.quantity = 0 THEN 'Нет в наличии'
        WHEN p.quantity < p.min_quantity THEN 'Мало'
        ELSE 'В наличии'
    END AS stock_status,
    p.location,
    p.weight_kg,
    p.dimensions
FROM parts p
LEFT JOIN categories c ON p.category_id = c.category_id
LEFT JOIN cars car ON p.car_id = car.car_id
LEFT JOIN suppliers s ON p.supplier_id = s.supplier_id;

-- Вьюха для просмотра заказов с деталями
CREATE VIEW orders_details AS
SELECT 
    o.order_id,
    p.part_number,
    p.name AS part_name,
    o.order_type,
    CASE o.order_type 
        WHEN 'purchase' THEN 'Закупка'
        WHEN 'sale' THEN 'Продажа'
    END AS order_type_name,
    o.quantity,
    o.unit_price,
    o.total_price,
    o.client_name,
    o.client_phone,
    o.order_date,
    o.status,
    CASE o.status
        WHEN 'pending' THEN 'В обработке'
        WHEN 'completed' THEN 'Завершен'
        WHEN 'cancelled' THEN 'Отменен'
    END AS status_name,
    o.notes,
    c.name AS category,
    CONCAT(car.brand, ' ', car.model) AS car_info
FROM orders o
JOIN parts p ON o.part_id = p.part_id
LEFT JOIN categories c ON p.category_id = c.category_id
LEFT JOIN cars car ON p.car_id = car.car_id;

-- Вьюха для анализа запасов
CREATE VIEW inventory_analysis AS
SELECT 
    category,
    COUNT(*) AS total_parts,
    SUM(quantity) AS total_quantity,
    SUM(quantity * cost_price) AS total_inventory_value,
    AVG(price) AS avg_price,
    MIN(quantity) AS min_stock,
    MAX(quantity) AS max_stock,
    SUM(CASE WHEN quantity < min_quantity THEN 1 ELSE 0 END) AS low_stock_count
FROM parts_details
GROUP BY category;

-- 10. СОЗДАНИЕ ПРОЦЕДУР И ТРИГГЕРОВ

-- Триггер для обновления количества запчастей при заказе
DELIMITER $$
CREATE TRIGGER update_part_quantity_on_order
AFTER INSERT ON orders
FOR EACH ROW
BEGIN
    IF NEW.order_type = 'purchase' THEN
        -- Увеличиваем количество при закупке
        UPDATE parts 
        SET quantity = quantity + NEW.quantity
        WHERE part_id = NEW.part_id;
    ELSEIF NEW.order_type = 'sale' THEN
        -- Уменьшаем количество при продаже
        UPDATE parts 
        SET quantity = quantity - NEW.quantity
        WHERE part_id = NEW.part_id;
    END IF;
END$$
DELIMITER ;

-- Триггер для проверки достаточного количества при продаже
DELIMITER $$
CREATE TRIGGER check_stock_before_sale
BEFORE INSERT ON orders
FOR EACH ROW
BEGIN
    DECLARE current_qty INT;
    
    IF NEW.order_type = 'sale' THEN
        SELECT quantity INTO current_qty 
        FROM parts 
        WHERE part_id = NEW.part_id;
        
        IF current_qty < NEW.quantity THEN
            SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Недостаточно товара на складе';
        END IF;
    END IF;
END$$
DELIMITER ;

-- Процедура для получения отчета по продажам за период
DELIMITER $$
CREATE PROCEDURE GetSalesReport(IN start_date DATE, IN end_date DATE)
BEGIN
    SELECT 
        p.part_number,
        p.name AS part_name,
        c.name AS category,
        COUNT(o.order_id) AS sales_count,
        SUM(o.quantity) AS total_quantity,
        SUM(o.total_price) AS total_revenue,
        AVG(o.unit_price) AS avg_price
    FROM orders o
    JOIN parts p ON o.part_id = p.part_id
    LEFT JOIN categories c ON p.category_id = c.category_id
    WHERE o.order_type = 'sale'
        AND o.order_date BETWEEN start_date AND end_date
        AND o.status = 'completed'
    GROUP BY p.part_id
    ORDER BY total_revenue DESC;
END$$
DELIMITER ;

-- 11. ПРОСМОТР РЕЗУЛЬТАТОВ
SELECT '=== ИНФОРМАЦИЯ О БАЗЕ ДАННЫХ ===' AS '';
SELECT DATABASE() AS 'Текущая БД';

SELECT '=== ТАБЛИЦЫ В БАЗЕ ДАННЫХ ===' AS '';
SHOW TABLES;

SELECT '=== ПЕРВЫЕ 5 ЗАПЧАСТЕЙ ===' AS '';
SELECT part_number, name, price, quantity FROM parts LIMIT 5;

SELECT '=== СТАТУС ЗАПАСОВ ===' AS '';
SELECT category, stock_status, COUNT(*) as count 
FROM parts_details 
GROUP BY category, stock_status 
ORDER BY category, stock_status;

SELECT '=== ОБЩАЯ СТАТИСТИКА ===' AS '';
SELECT 
    (SELECT COUNT(*) FROM parts) AS total_parts,
    (SELECT SUM(quantity) FROM parts) AS total_quantity,
    (SELECT SUM(quantity * cost_price) FROM parts) AS inventory_value,
    (SELECT COUNT(*) FROM orders WHERE order_type = 'sale' AND status = 'completed') AS completed_sales,
    (SELECT SUM(total_price) FROM orders WHERE order_type = 'sale' AND status = 'completed') AS total_revenue;