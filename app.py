from flask import Flask, render_template, request, jsonify
from calculator import calculate_solar_potential
import logging

app = Flask(__name__)
app.config['SECRET_KEY'] = 'solar-calc-secret-key'

# Configure logging
logging.basicConfig(level=logging.INFO)

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/calculate', methods=['POST'])
def calculate():
    try:
        # Get form data
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['home_sqft', 'stories', 'roof_type', 'roof_direction', 'roof_pitch', 'shade_trees']
        for field in required_fields:
            if field not in data or not data[field]:
                return jsonify({'error': f'Missing required field: {field}'}), 400
        
        # Convert numeric fields
        user_input = {
            'home_sqft': float(data['home_sqft']),
            'stories': int(data['stories']),
            'roof_type': data['roof_type'],
            'roof_direction': data['roof_direction'],
            'roof_pitch': data['roof_pitch'],
            'shade_trees': data['shade_trees'],
            'utility_rate': float(data.get('utility_rate', 0.14)),  # Texas average
            'latitude': float(data.get('latitude', 30.27))  # Austin default
        }
        
        # Calculate solar potential
        result = calculate_solar_potential(user_input)
        
        logging.info(f"Calculation completed for {user_input['home_sqft']} sqft home")
        return jsonify(result)
        
    except ValueError as e:
        logging.error(f"Value error: {str(e)}")
        return jsonify({'error': 'Invalid numeric input'}), 400
    except Exception as e:
        logging.error(f"Calculation error: {str(e)}")
        return jsonify({'error': 'Calculation failed'}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)