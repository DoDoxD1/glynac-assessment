from flask import Flask, jsonify, request
import json
import os

app = Flask(__name__)

# Load customer data from JSON file
def load_customers():
    json_path = os.path.join(os.path.dirname(__file__), 'data', 'customers.json')
    with open(json_path, 'r') as f:
        return json.load(f)

CUSTOMERS = load_customers()

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'flask-mock-server'
    }), 200

@app.route('/api/customers', methods=['GET'])
def get_customers():
    """Get paginated list of customers"""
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
    """Get single customer by ID"""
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
