#!/bin/bash

BASE_URL="http://127.0.0.1:59993"

# Helper function to print test results
function check_result() {
    if [ $? -eq 0 ]; then
        echo "✔  $1"
    else
        echo "❌ $1"
    fi
}

# --- 1. Setup Database ---
echo "--- 1. Setup Database ---"
curl -s -X POST $BASE_URL/util/setup_database -H "Content-Type: application/json" -d '{}'
echo ""
check_result "Database setup (core_user, products, product_links tables created)"

# --- 2. Login --- 
echo "\n--- 2. Login ---"
# Admin login
curl -s -X POST $BASE_URL/login -H "Content-Type: application/json" -d '{"username": "admin", "password": "adminpass"}'
echo ""
check_result "Admin login success"

# Vendor login
curl -s -X POST $BASE_URL/login -H "Content-Type: application/json" -d '{"username": "vendor", "password": "vendorpass"}'
echo ""
check_result "Vendor login success"

# Invalid login
curl -s -X POST $BASE_URL/login -H "Content-Type: application/json" -d '{"username": "wrong", "password": "wrong"}'
echo ""
check_result "Invalid login"

# --- 3. Admin: Set User ---
echo "\n--- 3. Admin: Set User ---"
# Create a new user
curl -s -X POST $BASE_URL/admin/set_user -H "Content-Type: application/json" -d '{"username": "newuser", "password": "newpass", "role": "newrole"}'
echo ""
check_result "Admin creates new user"

# Update existing user
curl -s -X POST $BASE_URL/admin/set_user -H "Content-Type: application/json" -d '{"username": "newuser2", "password": "newpass2", "role": "newrole"}'
echo ""
check_result "Admin updates existing user"

# --- 4. Vendor: Product Management ---
echo "\n--- 4. Vendor: Product Management ---"
# Add product
curl -s -X POST $BASE_URL/vendor/add_product -H "Content-Type: application/json" -d '{"name": "Test Product", "price": 10.99, "unit": "kg", "stock": 100}'
echo ""
check_result "Vendor adds a product"

# Add another product
curl -s -X POST $BASE_URL/vendor/add_product -H "Content-Type: application/json" -d '{"name": "Another Product", "price": 5.99, "unit": "item"}'
echo ""
check_result "Vendor adds another product"

# Get all products
echo "\n--- Get All Products ---"
curl -s -X GET $BASE_URL/vendor/products
echo ""
check_result "Vendor gets all products"

# Update product
echo "\n--- Update Product ---"
curl -s -X PUT $BASE_URL/vendor/update_product/1 -H "Content-Type: application/json" -d '{"price": 12.99, "stock": 90}'
echo ""
check_result "Vendor updates a product"

# Link products
echo "\n--- Link Products ---"
curl -s -X POST $BASE_URL/vendor/link_products -H "Content-Type: application/json" -d '{"product_id": 1, "linked_product_id": 2}'
echo ""
check_result "Vendor links two products"

# Remove product
echo "\n--- Remove Product ---"
curl -s -X DELETE $BASE_URL/vendor/remove_product/2
echo ""
check_result "Vendor removes a product"

# --- 5. Edge Cases ---
echo "\n--- 5. Edge Cases ---"
# Add product with missing fields
curl -s -X POST $BASE_URL/vendor/add_product -H "Content-Type: application/json" -d '{"name": "Incomplete Product"}'
echo ""
check_result "Edge Case: Add product with missing fields (should fail gracefully)"

# Update non-existent product
curl -s -X PUT $BASE_URL/vendor/update_product/999 -H "Content-Type: application/json" -d '{"price": 99.99}'
echo ""
check_result "Edge Case: Update non-existent product"

# Remove non-existent product
curl -s -X DELETE $BASE_URL/vendor/remove_product/999
echo ""
check_result "Edge Case: Remove non-existent product"

# Link non-existent products
curl -s -X POST $BASE_URL/vendor/link_products -H "Content-Type: application/json" -d '{"product_id": 1, "linked_product_id": 999}'
echo ""
check_result "Edge Case: Link non-existent product"

# Invalid route
curl -s -X GET $BASE_URL/invalid_route
echo ""
check_result "Edge Case: Access invalid route"
