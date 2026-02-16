
# Create Flask app
app = Flask(__name__)

# Load model when app starts
predictor = None

def initialize_predictor(model_file='best_churn_model_logistic_regression.pkl'):
    """Initialize the predictor with saved model"""
    global predictor
    predictor = ChurnPredictor(model_file)


# Simple HTML page for testing
HOME_PAGE = """
<!DOCTYPE html>
<html>
<head>
    <title>Churn Prediction API</title>
    <style>
        body { 
            font-family: Arial; 
            max-width: 800px; 
            margin: 50px auto; 
            padding: 20px;
            background: #f5f5f5;
        }
        .container {
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }
        h1 { color: #333; }
        .endpoint {
            background: #f9f9f9;
            padding: 15px;
            margin: 15px 0;
            border-left: 4px solid #4CAF50;
            border-radius: 5px;
        }
        code {
            background: #e8e8e8;
            padding: 3px 8px;
            border-radius: 3px;
            font-family: monospace;
        }
        .method {
            display: inline-block;
            padding: 4px 8px;
            background: #4CAF50;
            color: white;
            border-radius: 3px;
            font-size: 12px;
            font-weight: bold;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 Telco Churn Prediction API</h1>
        <p>Model: <strong>{{ model_name }}</strong></p>
        <p>Accuracy: <strong>{{ accuracy }}</strong></p>
        
        <h2>Available Endpoints:</h2>
        
        <div class="endpoint">
            <span class="method">POST</span> <code>/predict</code>
            <p>Predict churn for a single customer</p>
            <p><strong>Example request:</strong></p>
            <pre>{
    "features": [1.2, 0.5, 3.4, ...]
}</pre>
        </div>
        
        <div class="endpoint">
            <span class="method">POST</span> <code>/predict_batch</code>
            <p>Predict churn for multiple customers</p>
            <p><strong>Send CSV file</strong> with customer data</p>
        </div>
        
        <div class="endpoint">
            <span class="method">GET</span> <code>/health</code>
            <p>Check if API is running</p>
        </div>
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    """Home page showing API info"""
    return render_template_string(
        HOME_PAGE,
        model_name=predictor.model_name,
        accuracy=f"{predictor.accuracy:.2%}"
    )

@app.route('/health', methods=['GET'])
def health():
    """Check if API is working"""
    return jsonify({
        'status': 'healthy',
        'model': predictor.model_name,
        'accuracy': predictor.accuracy
    })

@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict churn for a single customer
    
    Expected JSON:
    {
        "features": [value1, value2, value3, ...]
    }
    """
    try:
        data = request.get_json()
        features = data['features']
        
        result = predictor.predict_single(features)
        
        return jsonify({
            'success': True,
            'prediction': result
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@app.route('/predict_batch', methods=['POST'])
def predict_batch():
    """
    Predict churn for multiple customers
    Send CSV file in the request
    """
    try:
        # Get CSV file from request
        file = request.files['file']
        df = pd.read_csv(file)
        
        # Make predictions
        results = predictor.predict_batch(df)
        
        # Convert to JSON
        return jsonify({
            'success': True,
            'predictions': results.to_dict(orient='records'),
            'total_customers': len(results),
            'high_risk_count': int((results['risk_level'] == 'HIGH').sum())
        })
    
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

