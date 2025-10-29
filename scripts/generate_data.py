#!/usr/bin/env python3
"""
Data Generator for Nola God Level 2 Project

This script generates realistic sales data for testing and development purposes.
It creates data for stores, sales channels, products, customers, sales, and sale items.

Usage:
    python generate_data.py --rows 500000 --months 12 --stores 5 --channels 5

Arguments:
    --rows: Number of sales records to generate (default: 100000)
    --months: Number of months back from today to generate data (default: 12)
    --stores: Number of stores to generate (default: 5)
    --channels: Number of sales channels to generate (default: 5)

Requirements:
    pip install psycopg2-binary faker python-dotenv
"""

import argparse
import random
import sys
from datetime import datetime, timedelta
from decimal import Decimal
from typing import List, Dict, Any
import psycopg2
from psycopg2.extras import execute_batch
from faker import Faker
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize Faker for generating realistic data
fake = Faker('pt_BR')  # Brazilian Portuguese locale


class DataGenerator:
    def __init__(self, db_config: Dict[str, str]):
        """Initialize the data generator with database configuration."""
        self.db_config = db_config
        self.connection = None
        self.cursor = None

        # Data storage
        self.stores = []
        self.channels = []
        self.products = []
        self.customers = []

        # Configuration
        self.product_categories = [
            'Electronics', 'Clothing', 'Footwear', 'Beauty',
            'Home', 'Sports', 'Books', 'Accessories', 'Food', 'Toys'
        ]

        self.brands = {
            'Electronics': ['Samsung', 'Apple', 'Sony', 'LG', 'Dell', 'HP', 'Xiaomi'],
            'Clothing': ['Nike', 'Adidas', 'Zara', 'H&M', 'Lacoste', 'Calvin Klein'],
            'Footwear': ['Nike', 'Adidas', 'Puma', 'Vans', 'Converse', 'Havaianas'],
            'Beauty': ['Chanel', 'Dior', 'MAC', "L'Oréal", 'Maybelline', 'Natura'],
            'Home': ['IKEA', 'Philips', 'Brastemp', 'Electrolux', 'Nespresso'],
            'Sports': ['Nike', 'Adidas', 'Puma', 'Under Armour', 'Reebok'],
            'Books': ['Editora Globo', 'Companhia das Letras', 'Rocco', 'Saraiva'],
            'Accessories': ['Rolex', 'Casio', 'Fossil', 'Michael Kors', 'Gucci'],
            'Food': ['Nestlé', 'Unilever', 'Coca-Cola', 'Pepsi', 'Garoto'],
            'Toys': ['Mattel', 'Hasbro', 'LEGO', 'Estrela', 'Grow']
        }

        self.payment_methods = ['credit_card',
                                'debit_card', 'cash', 'pix', 'bank_transfer']
        self.brazilian_states = [
            'SP', 'RJ', 'MG', 'RS', 'PR', 'SC', 'BA', 'GO', 'PE', 'CE',
            'PA', 'PB', 'ES', 'RN', 'MT', 'MS', 'PI', 'AL', 'DF', 'SE'
        ]

    def connect_db(self):
        """Connect to the PostgreSQL database."""
        try:
            self.connection = psycopg2.connect(**self.db_config)
            self.cursor = self.connection.cursor()
            print("✅ Connected to database successfully")
        except Exception as e:
            print(f"❌ Error connecting to database: {e}")
            sys.exit(1)

    def close_db(self):
        """Close database connection."""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
        print("✅ Database connection closed")

    def generate_stores(self, num_stores: int):
        """Generate store data."""
        print(f"🏪 Generating {num_stores} stores...")

        stores_data = []
        for i in range(1, num_stores + 1):
            store = {
                'store_code': f'ST{i:03d}',
                'name': f'Nola Store {fake.city()}',
                'address': fake.street_address(),
                'city': fake.city(),
                'state': random.choice(self.brazilian_states),
                'country': 'Brazil',
                'postal_code': fake.postcode(),
                'manager_name': fake.name(),
                'phone': fake.phone_number(),
                'email': fake.email()
            }
            stores_data.append(store)

        # Insert stores
        insert_query = """
            INSERT INTO stores (store_code, name, address, city, state, country, 
                              postal_code, manager_name, phone, email)
            VALUES (%(store_code)s, %(name)s, %(address)s, %(city)s, %(state)s, 
                   %(country)s, %(postal_code)s, %(manager_name)s, %(phone)s, %(email)s)
            ON CONFLICT (store_code) DO UPDATE SET
                name = EXCLUDED.name,
                address = EXCLUDED.address,
                city = EXCLUDED.city,
                state = EXCLUDED.state,
                updated_at = CURRENT_TIMESTAMP
            RETURNING id, store_code
        """

        for store_data in stores_data:
            self.cursor.execute(insert_query, store_data)
            store_id, store_code = self.cursor.fetchone()
            self.stores.append({'id': store_id, 'code': store_code})

        self.connection.commit()
        print(f"✅ Generated {len(self.stores)} stores")

    def generate_channels(self, num_channels: int):
        """Generate sales channels data."""
        print(f"📱 Generating {num_channels} sales channels...")

        channel_types = [
            ('ONLINE', 'Online Store', 'E-commerce platform sales', 0.0350),
            ('RETAIL', 'Retail Store', 'Physical store sales', 0.0000),
            ('MOBILE', 'Mobile App', 'Mobile application sales', 0.0250),
            ('PHONE', 'Phone Sales', 'Telephone order sales', 0.0150),
            ('PARTNER', 'Partner Sales', 'Third-party partner sales', 0.0500),
            ('SOCIAL', 'Social Media', 'Social media sales', 0.0400),
            ('CATALOG', 'Catalog Sales', 'Catalog-based sales', 0.0200),
            ('KIOSK', 'Self-Service Kiosk', 'Automated kiosk sales', 0.0100)
        ]

        channels_data = []
        for i in range(min(num_channels, len(channel_types))):
            code, name, description, commission = channel_types[i]
            channel = {
                'channel_code': code,
                'name': name,
                'description': description,
                'commission_rate': commission
            }
            channels_data.append(channel)

        # Insert channels
        insert_query = """
            INSERT INTO sales_channels (channel_code, name, description, commission_rate)
            VALUES (%(channel_code)s, %(name)s, %(description)s, %(commission_rate)s)
            ON CONFLICT (channel_code) DO UPDATE SET
                name = EXCLUDED.name,
                description = EXCLUDED.description,
                commission_rate = EXCLUDED.commission_rate,
                updated_at = CURRENT_TIMESTAMP
            RETURNING id, channel_code
        """

        for channel_data in channels_data:
            self.cursor.execute(insert_query, channel_data)
            channel_id, channel_code = self.cursor.fetchone()
            self.channels.append({'id': channel_id, 'code': channel_code})

        self.connection.commit()
        print(f"✅ Generated {len(self.channels)} sales channels")

    def generate_products(self, num_products: int = 1000):
        """Generate product data."""
        print(f"📦 Generating {num_products} products...")

        products_data = []
        for i in range(1, num_products + 1):
            category = random.choice(self.product_categories)
            brand = random.choice(self.brands.get(category, ['Generic']))

            # Generate realistic prices based on category
            if category == 'Electronics':
                cost_price = round(random.uniform(200, 5000), 2)
                unit_price = round(cost_price * random.uniform(1.3, 2.5), 2)
            elif category == 'Clothing':
                cost_price = round(random.uniform(30, 500), 2)
                unit_price = round(cost_price * random.uniform(1.8, 3.0), 2)
            elif category == 'Beauty':
                cost_price = round(random.uniform(20, 1000), 2)
                unit_price = round(cost_price * random.uniform(1.5, 2.8), 2)
            else:
                cost_price = round(random.uniform(10, 1000), 2)
                unit_price = round(cost_price * random.uniform(1.4, 2.5), 2)

            product = {
                'product_code': f'PROD{i:06d}',
                'name': f'{brand} {fake.word().title()} {category[:-1] if category.endswith("s") else category}',
                'description': fake.text(max_nb_chars=200),
                'category': category,
                'brand': brand,
                'unit_price': unit_price,
                'cost_price': cost_price,
                'barcode': fake.ean13(),
                'weight': round(random.uniform(0.1, 50.0), 3),
                'dimensions': f'{random.randint(10, 100)}x{random.randint(10, 100)}x{random.randint(5, 50)} cm'
            }
            products_data.append(product)

        # Insert products in batches
        insert_query = """
            INSERT INTO products (product_code, name, description, category, brand, 
                                unit_price, cost_price, barcode, weight, dimensions)
            VALUES (%(product_code)s, %(name)s, %(description)s, %(category)s, %(brand)s,
                   %(unit_price)s, %(cost_price)s, %(barcode)s, %(weight)s, %(dimensions)s)
            ON CONFLICT (product_code) DO UPDATE SET
                name = EXCLUDED.name,
                unit_price = EXCLUDED.unit_price,
                updated_at = CURRENT_TIMESTAMP
            RETURNING id, product_code
        """

        execute_batch(self.cursor, insert_query, products_data, page_size=1000)

        # Get all product IDs
        self.cursor.execute(
            "SELECT id, product_code FROM products ORDER BY id")
        self.products = [{'id': row[0], 'code': row[1]}
                         for row in self.cursor.fetchall()]

        self.connection.commit()
        print(f"✅ Generated {len(self.products)} products")

    def generate_customers(self, num_customers: int):
        """Generate customer data."""
        print(f"👥 Generating {num_customers} customers...")

        customers_data = []
        for i in range(1, num_customers + 1):
            first_name = fake.first_name()
            last_name = fake.last_name()

            customer = {
                'customer_code': f'CUST{i:08d}',
                'first_name': first_name,
                'last_name': last_name,
                'email': fake.email(),
                'phone': fake.phone_number(),
                'date_of_birth': fake.date_of_birth(minimum_age=18, maximum_age=80),
                'gender': random.choice(['M', 'F', 'Other']),
                'address': fake.street_address(),
                'city': fake.city(),
                'state': random.choice(self.brazilian_states),
                'postal_code': fake.postcode(),
                'registration_date': fake.date_between(start_date='-2y', end_date='today')
            }
            customers_data.append(customer)

        # Insert customers in batches
        insert_query = """
            INSERT INTO customers (customer_code, first_name, last_name, email, phone,
                                 date_of_birth, gender, address, city, state, postal_code,
                                 registration_date)
            VALUES (%(customer_code)s, %(first_name)s, %(last_name)s, %(email)s, %(phone)s,
                   %(date_of_birth)s, %(gender)s, %(address)s, %(city)s, %(state)s,
                   %(postal_code)s, %(registration_date)s)
            ON CONFLICT (customer_code) DO UPDATE SET
                email = EXCLUDED.email,
                phone = EXCLUDED.phone,
                updated_at = CURRENT_TIMESTAMP
            RETURNING id, customer_code
        """

        execute_batch(self.cursor, insert_query,
                      customers_data, page_size=1000)

        # Get all customer IDs
        self.cursor.execute(
            "SELECT id, customer_code FROM customers ORDER BY id")
        self.customers = [{'id': row[0], 'code': row[1]}
                          for row in self.cursor.fetchall()]

        self.connection.commit()
        print(f"✅ Generated {len(self.customers)} customers")

    def generate_sales(self, num_sales: int, months_back: int):
        """Generate sales and sale items data."""
        print(f"💰 Generating {num_sales} sales records...")

        # Calculate date range
        end_date = datetime.now().date()
        start_date = end_date - timedelta(days=months_back * 30)

        sales_data = []
        sale_items_data = []

        for i in range(1, num_sales + 1):
            if i % 10000 == 0:
                print(f"   Generated {i}/{num_sales} sales...")

            # Generate sale data
            sale_date = fake.date_between(
                start_date=start_date, end_date=end_date)
            store = random.choice(self.stores)
            channel = random.choice(self.channels)
            customer = random.choice(self.customers)

            # Generate sale items (1-5 items per sale)
            num_items = random.randint(1, 5)
            sale_total = 0
            current_sale_items = []

            for _ in range(num_items):
                product = random.choice(self.products)
                quantity = random.randint(1, 3)

                # Get product price from database
                self.cursor.execute(
                    "SELECT unit_price FROM products WHERE id = %s",
                    (product['id'],)
                )
                unit_price = self.cursor.fetchone()[0]

                # Apply random discount (0-20%)
                discount_amount = round(
                    float(unit_price) * random.uniform(0, 0.2), 2)
                discounted_price = float(unit_price) - discount_amount
                item_total = round(discounted_price * quantity, 2)
                sale_total += item_total

                sale_item = {
                    'sale_id': None,  # Will be set after sale is inserted
                    'product_id': product['id'],
                    'quantity': quantity,
                    'unit_price': float(unit_price),
                    'discount_amount': discount_amount,
                    'total_amount': item_total
                }
                current_sale_items.append(sale_item)

            # Calculate sale totals
            discount_total = sum(item['discount_amount']
                                 for item in current_sale_items)
            tax_amount = round(sale_total * 0.1, 2)  # 10% tax
            net_amount = sale_total + tax_amount

            sale = {
                'sale_code': f'SALE{i:010d}',
                'store_id': store['id'],
                'channel_id': channel['id'],
                'customer_id': customer['id'],
                'sale_date': sale_date,
                'sale_time': fake.time(),
                'total_amount': sale_total,
                'discount_amount': discount_total,
                'tax_amount': tax_amount,
                'net_amount': net_amount,
                'payment_method': random.choice(self.payment_methods),
                'payment_status': random.choices(
                    ['completed', 'pending', 'cancelled'],
                    weights=[0.85, 0.10, 0.05]
                )[0],
                'notes': fake.text(max_nb_chars=100) if random.random() < 0.3 else None
            }

            sales_data.append((sale, current_sale_items))

        # Insert sales and sale items
        print("   Inserting sales into database...")

        sale_insert_query = """
            INSERT INTO sales (sale_code, store_id, channel_id, customer_id, sale_date,
                             sale_time, total_amount, discount_amount, tax_amount,
                             net_amount, payment_method, payment_status, notes)
            VALUES (%(sale_code)s, %(store_id)s, %(channel_id)s, %(customer_id)s,
                   %(sale_date)s, %(sale_time)s, %(total_amount)s, %(discount_amount)s,
                   %(tax_amount)s, %(net_amount)s, %(payment_method)s, %(payment_status)s,
                   %(notes)s)
            RETURNING id
        """

        item_insert_query = """
            INSERT INTO sale_items (sale_id, product_id, quantity, unit_price,
                                  discount_amount, total_amount)
            VALUES %s
        """

        batch_size = 1000
        for i in range(0, len(sales_data), batch_size):
            batch = sales_data[i:i + batch_size]

            for sale_data, items_data in batch:
                # Insert sale
                self.cursor.execute(sale_insert_query, sale_data)
                sale_id = self.cursor.fetchone()[0]

                # Prepare sale items
                items_values = []
                for item in items_data:
                    items_values.append((
                        sale_id, item['product_id'], item['quantity'],
                        item['unit_price'], item['discount_amount'], item['total_amount']
                    ))

                # Insert sale items
                if items_values:
                    execute_batch(
                        self.cursor,
                        "INSERT INTO sale_items (sale_id, product_id, quantity, unit_price, discount_amount, total_amount) VALUES (%s, %s, %s, %s, %s, %s)",
                        items_values,
                        page_size=100
                    )

            self.connection.commit()
            print(
                f"   Committed batch {i//batch_size + 1}/{(len(sales_data) + batch_size - 1)//batch_size}")

        print(f"✅ Generated {num_sales} sales with items")

    def generate_summary_data(self):
        """Generate sales summary data for analytics."""
        print("📊 Generating sales summary data...")

        summary_query = """
            INSERT INTO sales_summary (summary_date, store_id, channel_id, total_sales,
                                     total_transactions, avg_ticket_size, top_product_id)
            SELECT 
                s.sale_date,
                s.store_id,
                s.channel_id,
                SUM(s.net_amount) as total_sales,
                COUNT(*) as total_transactions,
                AVG(s.net_amount) as avg_ticket_size,
                (
                    SELECT si.product_id 
                    FROM sale_items si 
                    JOIN sales s2 ON si.sale_id = s2.id 
                    WHERE s2.sale_date = s.sale_date 
                      AND s2.store_id = s.store_id 
                      AND s2.channel_id = s.channel_id
                    GROUP BY si.product_id 
                    ORDER BY SUM(si.quantity) DESC 
                    LIMIT 1
                ) as top_product_id
            FROM sales s
            WHERE s.payment_status = 'completed'
            GROUP BY s.sale_date, s.store_id, s.channel_id
            ON CONFLICT (summary_date, store_id, channel_id) DO UPDATE SET
                total_sales = EXCLUDED.total_sales,
                total_transactions = EXCLUDED.total_transactions,
                avg_ticket_size = EXCLUDED.avg_ticket_size,
                top_product_id = EXCLUDED.top_product_id,
                created_at = CURRENT_TIMESTAMP
        """

        self.cursor.execute(summary_query)
        self.connection.commit()

        # Get summary count
        self.cursor.execute("SELECT COUNT(*) FROM sales_summary")
        summary_count = self.cursor.fetchone()[0]

        print(f"✅ Generated {summary_count} sales summary records")

    def run(self, num_sales: int, months_back: int, num_stores: int, num_channels: int):
        """Run the complete data generation process."""
        print("🚀 Starting data generation process...")
        print(f"   Sales records: {num_sales:,}")
        print(f"   Time period: {months_back} months")
        print(f"   Stores: {num_stores}")
        print(f"   Channels: {num_channels}")
        print()

        try:
            self.connect_db()

            # Generate base data
            self.generate_stores(num_stores)
            self.generate_channels(num_channels)
            # Reasonable product count
            self.generate_products(min(1000, num_sales // 50))
            # Reasonable customer count
            self.generate_customers(min(50000, num_sales // 10))

            # Generate sales data
            self.generate_sales(num_sales, months_back)

            # Generate summary data
            self.generate_summary_data()

            print("\n🎉 Data generation completed successfully!")

            # Print statistics
            self.print_statistics()

        except Exception as e:
            print(f"\n❌ Error during data generation: {e}")
            if self.connection:
                self.connection.rollback()
            raise
        finally:
            self.close_db()

    def print_statistics(self):
        """Print database statistics after data generation."""
        try:
            self.connect_db()

            tables = ['stores', 'sales_channels', 'products',
                      'customers', 'sales', 'sale_items', 'sales_summary']

            print("\n📈 Database Statistics:")
            print("-" * 40)

            for table in tables:
                self.cursor.execute(f"SELECT COUNT(*) FROM {table}")
                count = self.cursor.fetchone()[0]
                print(f"{table.ljust(15)}: {count:,} records")

            # Additional statistics
            self.cursor.execute("""
                SELECT 
                    MIN(sale_date) as earliest_sale,
                    MAX(sale_date) as latest_sale,
                    SUM(net_amount) as total_revenue
                FROM sales 
                WHERE payment_status = 'completed'
            """)

            earliest, latest, revenue = self.cursor.fetchone()

            print("-" * 40)
            print(f"Date range      : {earliest} to {latest}")
            print(f"Total revenue   : R$ {revenue:,.2f}")

        except Exception as e:
            print(f"Error getting statistics: {e}")
        finally:
            self.close_db()


def main():
    """Main function to parse arguments and run data generation."""
    parser = argparse.ArgumentParser(
        description='Generate realistic sales data for Nola God Level 2 project',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python generate_data.py --rows 500000
  python generate_data.py --rows 100000 --months 6 --stores 3 --channels 3
  python generate_data.py --rows 1000000 --months 24 --stores 10 --channels 8
        """
    )

    parser.add_argument(
        '--rows',
        type=int,
        default=100000,
        help='Number of sales records to generate (default: 100000)'
    )

    parser.add_argument(
        '--months',
        type=int,
        default=12,
        help='Number of months back from today to generate data (default: 12)'
    )

    parser.add_argument(
        '--stores',
        type=int,
        default=5,
        help='Number of stores to generate (default: 5)'
    )

    parser.add_argument(
        '--channels',
        type=int,
        default=5,
        help='Number of sales channels to generate (default: 5)'
    )

    args = parser.parse_args()

    # Validate arguments
    if args.rows <= 0:
        print("❌ Error: Number of rows must be positive")
        sys.exit(1)

    if args.months <= 0:
        print("❌ Error: Number of months must be positive")
        sys.exit(1)

    if args.stores <= 0:
        print("❌ Error: Number of stores must be positive")
        sys.exit(1)

    if args.channels <= 0:
        print("❌ Error: Number of channels must be positive")
        sys.exit(1)

    # Database configuration
    db_config = {
        'host': os.getenv('POSTGRES_HOST', 'localhost'),
        'port': os.getenv('POSTGRES_PORT', '5432'),
        'database': os.getenv('POSTGRES_DB', 'nola_db'),
        'user': os.getenv('POSTGRES_USER', 'postgres'),
        'password': os.getenv('POSTGRES_PASSWORD', 'postgres123')
    }

    print("🎯 Nola God Level 2 - Data Generator")
    print("=" * 50)

    # Create and run data generator
    generator = DataGenerator(db_config)
    generator.run(args.rows, args.months, args.stores, args.channels)


if __name__ == '__main__':
    main()
