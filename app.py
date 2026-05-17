from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS


# Create a Flask application
app = Flask(__name__)
# Enable CORS for all routes
CORS(app)

# Configure the database URI 
# This creates a file called 'orders.db' in the project folder
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///orders.db'
app.config['SQLALCHEMY_TRACK_NOTIFICATIONS'] = False

# Create a SQLAlchemy database instance
db = SQLAlchemy(app)

# Define a model for the Order table
class Order(db.Model):
    id = db.Column(db.Integer, primary_key=True) # Unique id for each order
    item_name = db.Column(db.String(100), nullable=False) # Name of the item ordered
    quantity = db.Column(db.Integer, default=1) # Quantity of the item ordered


# Create the actual database file
with app.app_context():
    db.create_all()


# Define a route for the home page
@app.route('/')
def home():
    return jsonify({"message": "Server and Database are ready!"})


# Define a route to create a new order
@app.route('/add_order', methods=['POST'])
def add_order():
    # get the data sent from the frontend
    data = request.get_json()

    # check if the user actually sent the required fields
    if not data or 'item_name' not in data:
        return jsonify({"message": "Order could not be placed. Missing item name."}), 400

    # create a new order object using our model
    new_order = Order(item_name=data['item_name'], quantity=data.get('quantity', 1))

    # add the new order to the database session and commit it
    db.session.add(new_order)
    db.session.commit()

    return jsonify({"message": "order successfully placed!", "order_id": new_order.id}), 201


# Define a route to get all orders
@app.route('/get_orders', methods=['GET'])
def get_orders():
    # query the database for all orders
    all_orders = Order.query.all()

    # Convert the database rows into a list of python dictionaries
    results = []
    for order in all_orders:
        results.append({
            "id": order.id,
            "item_name": order.item_name,
            "quantity": order.quantity
        })

    return jsonify(results)

# Define a route to delete an order by id
@app.route('/delete_order/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    # look for the order in the database by its ID
    order_to_delete = Order.query.get(order_id)

    # If it exists, delete it
    if order_to_delete:
        db.session.delete(order_to_delete)
        db.session.commit()
        return jsonify({"message": f"Order #{order_id} deleted successfully!"}), 200
    
    # If it doesn't exist, return an error message
    return jsonify({"message": "Order not found"}), 404

# define a route to update an order by id
@app.route('/update_order/<int:order_id>', methods=['PUT'])
def update_order(order_id):
    # get the data sent from the frontend
    data = request.get_json()

    # look for the order in the database by its ID
    
    order_to_update = Order.query.get(order_id)

    # if the order exists, update it
    if order_to_update:
        # check if the user sent a new item name
        order_to_update.item_name = data['item_name'] if 'item_name' in data else order_to_update.item_name
        # check if the user sent a new quantity
        order_to_update.quantity = data['quantity'] if 'quantity' in data else order_to_update.quantity
    
    # save the changes to the database
        db.session.commit()
        return jsonify({"message": f"Order #{order_id} updated successfully!"}), 200
    
    # if the order doesn't exist, return an error message
    return jsonify({"message": "Order not found"}), 404


# run the server
if __name__ == '__main__':
    app.run(debug=True)

