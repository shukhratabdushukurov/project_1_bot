USER_TABLE_SQL = '''
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    chat_id BIGINT NOT NULL UNIQUE,
    username VARCHAR(30)
);'''

CATEGORIES_TABLE_SQL = '''
CREATE TABLE IF NOT EXISTS categories (
    id SERIAL PRIMARY KEY,
    name VARCHAR(40)
);'''

PRODUCT_TABLE_SQL = '''
CREATE TABLE IF NOT EXISTS products (
    id SERIAL PRIMARY KEY,
    name VARCHAR(60),
    price INTEGER,
    quantity INTEGER,
    category_id INTEGER REFERENCES categories(id)
);'''

TABLE_EXISTS_SQL = '''
SELECT EXISTS (
    SELECT 1 FROM information_schema.tables 
    WHERE table_schema = 'public'
    AND table_name = %s
);'''

TABLES_DATA = {
    'users': USER_TABLE_SQL,
    'categories': CATEGORIES_TABLE_SQL,
    'products': PRODUCT_TABLE_SQL,
}
