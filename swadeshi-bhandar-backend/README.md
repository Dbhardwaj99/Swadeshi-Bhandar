
# Swadeshi Bhandar Backend

This is the backend server for the Swadeshi Bhandar application.

## Setup

1. **Create a virtual environment:**
   ```bash
   python3 -m venv venv
   ```

2. **Activate the virtual environment:**
   ```bash
   source venv/bin/activate
   ```

3. **Install the dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Create a `.env` file** with the following environment variables:
   ```
   dbname=<your_db_name>
   user=<your_db_user>
   password=<your_db_password>
   host=<your_db_host>
   port=<your_db_port>
   ```

5. **Run the application:**
   ```bash
   export $(cat .env | xargs) && python main.py
   ```

## API Endpoints

- `POST /login`: User login.
- `POST /admin/set_user`: Create or update a user (admin only).
- `POST /vendor/add_product`: Add a new product (vendor only).
- `PUT /vendor/update_product/<product_id>`: Update a product (vendor only).
- `DELETE /vendor/remove_product/<product_id>`: Remove a product (vendor only).
- `POST /vendor/link_products`: Link two products together (vendor only).
- `GET /vendor/products`: Get a list of all products (vendor only).

## Testing

To run the tests, first make sure you have the development dependencies installed. Then, run the following command:

```bash
source venv/bin/activate && python3 -m unittest test_app.py
```
