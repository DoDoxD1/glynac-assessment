from flask import Flask, jsonify, request
from flasgger import Swagger
import json
import os

app = Flask(__name__)
swagger = Swagger(app)

# Load customer data from JSON file
def load_customers():
    json_path = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')
    with open(json_path, 'r') as f:
        return json.load(f)

CUSTOMERS = load_customers()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint
    ---
    responses:
      200:
        description: Returns status healthy
    """
    return jsonify({
        'status': 'healthy',
        'service': 'flask-mock-server'
    }), 200

@app.route('/api/customers', methods=['GET'])
def get_customers():
    """Get paginated list of customers
    ---
    parameters:
      - name: page
        in: query
        type: integer
        required: false
        default: 1
      - name: limit
        in: query
        type: integer
        required: false
        default: 10
    responses:
      200:
        description: A list of customers
      400:
        description: Invalid pagination parameters
    """
    try:
        # Get pagination parameters
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 10))
        
        # Validate parameters
        if page < 1:
            page = 1
        if limit < 1:
            limit = 10
        if limit > 100:
            limit = 100
            
        # Calculate pagination
        total = len(CUSTOMERS)
        start_idx = (page - 1) * limit
        end_idx = start_idx + limit
        
        # Get paginated data
        paginated_data = CUSTOMERS[start_idx:end_idx]
        
        return jsonify({
            'data': paginated_data,
            'total': total,
            'page': page,
            'limit': limit
        }), 200
        
    except ValueError:
        return jsonify({
            'error': 'Invalid pagination parameters'
        }), 400

@app.route('/api/customers/<customer_id>', methods=['GET'])
def get_customer(customer_id):
    """Get single customer by ID
    ---
    parameters:
      - name: customer_id
        in: path
        type: string
        required: true
        description: The ID of the customer
    responses:
      200:
        description: Customer details
      404:
        description: Customer not found
    """
    customer = next((c for c in CUSTOMERS if c['customer_id'] == customer_id), None)
    
    if customer:
        return jsonify(customer), 200
    else:
        return jsonify({
            'error': 'Customer not found',
            'customer_id': customer_id
        }), 404

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
