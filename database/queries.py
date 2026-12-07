USER_TABLE_SQL = '''
CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    chat_id BIGINT NOT NULL UNIQUE,
    username VARCHAR(30)
);'''

CATEGORY_TABLE_SQL = '''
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