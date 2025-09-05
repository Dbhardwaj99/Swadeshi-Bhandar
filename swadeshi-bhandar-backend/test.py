
import unittest
import json
import os
import psycopg2
from main import app

with open('.env', 'r') as f:
    for line in f:
        if line.strip() and not line.startswith('#'):
            key, value = line.strip().split('=', 1)
            os.environ[key] = value

class FlaskTestCase(unittest.TestCase):

    def setUp(self):
        self.app = app.test_client()
        self.app.testing = True
        self.conn = psycopg2.connect(
            dbname=os.getenv("dbname"),
            user=os.getenv("user"),
            password=os.getenv("password"),
            host=os.getenv("host"),
            port=os.getenv("port")
        )
        self.cur = self.conn.cursor()
        self.cur.execute("DROP TABLE IF EXISTS product_links, products, core_user CASCADE;")
        self.cur.execute("""
            CREATE TABLE core_user (
                id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                role TEXT CHECK (role IN ('vendor', 'customer', 'admin')) NOT NULL,
                created_at TIMESTAMP DEFAULT NOW()
            );
        """)
        self.cur.execute("""
            CREATE TABLE products (
                id BIGSERIAL PRIMARY KEY,
                name TEXT NOT NULL,
                description TEXT,
                price NUMERIC(10, 2) NOT NULL,
                unit TEXT CHECK (unit IN ('item', 'kg', 'gm', 'litre', 'ml', 'packet', 'loose')) NOT NULL,
                stock INT NOT NULL DEFAULT 0,
                is_active BOOLEAN DEFAULT TRUE,
                created_at TIMESTAMP DEFAULT NOW()
            );
        """)
        self.cur.execute("""
            CREATE TABLE product_links (
                id BIGSERIAL PRIMARY KEY,
                product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
                linked_product_id BIGINT NOT NULL REFERENCES products(id) ON DELETE CASCADE,
                UNIQUE (product_id, linked_product_id)
            );
        """)
        self.conn.commit()

    def tearDown(self):
        self.cur.execute("DROP TABLE IF EXISTS product_links, products, core_user CASCADE;")
        self.conn.commit()
        self.cur.close()
        self.conn.close()

    def test_login(self):
        self.cur.execute("INSERT INTO core_user (username, password, role) VALUES ('admin', 'admin', 'admin')")
        self.conn.commit()
        response = self.app.post('/login',
                                 data=json.dumps(dict(username='admin', password='admin')),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 200)

    def test_set_user(self):
        response = self.app.post('/admin/set_user',
                                 data=json.dumps(dict(username='testuser', password='testpassword', role='vendor')),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 200)

    def test_add_product(self):
        response = self.app.post('/vendor/add_product',
                                 data=json.dumps(dict(name='New Product', price=15.0, unit='item', stock=50)),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 200)

    def test_update_product(self):
        self.cur.execute("INSERT INTO products (name, price, unit, stock) VALUES ('Test Product', 10.0, 'kg', 100)")
        self.conn.commit()
        response = self.app.put('/vendor/update_product/1',
                                data=json.dumps(dict(price=12.0)),
                                content_type='application/json')
        self.assertEqual(response.status_code, 200)

    def test_remove_product(self):
        self.cur.execute("INSERT INTO products (name, price, unit, stock) VALUES ('Test Product', 10.0, 'kg', 100)")
        self.conn.commit()
        response = self.app.delete('/vendor/remove_product/1')
        self.assertEqual(response.status_code, 200)

    def test_link_products(self):
        self.cur.execute("INSERT INTO products (name, price, unit, stock) VALUES ('Test Product', 10.0, 'kg', 100)")
        self.cur.execute("INSERT INTO products (name, price, unit, stock) VALUES ('Another Product', 20.0, 'item', 50)")
        self.conn.commit()
        response = self.app.post('/vendor/link_products',
                                 data=json.dumps(dict(product_id=1, linked_product_id=2)),
                                 content_type='application/json')
        self.assertEqual(response.status_code, 200)

    def test_get_products(self):
        self.cur.execute("INSERT INTO products (name, price, unit, stock) VALUES ('Test Product', 10.0, 'kg', 100)")
        self.conn.commit()
        response = self.app.get('/vendor/products')
        self.assertEqual(response.status_code, 200)

if __name__ == '__main__':
    unittest.main()
