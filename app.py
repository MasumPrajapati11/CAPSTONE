from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import pandas as pd
import numpy as np
import sqlite3
import joblib
import os
import json

# ============================================
# FLASK APP INITIALIZE
# ============================================
app = Flask(
    __name__,
    template_folder='../frontend/templates',
    static_folder='../frontend/static'
)
CORS(app)

# ============================================
# FILE PATHS
# ============================================
BASE_DIR   = os.path.dirname(os.path.abspath(__file__))
DATA_DIR   = os.path.join(BASE_DIR, 'data')
MODELS_DIR = os.path.join(BASE_DIR, 'models')

# ============================================
# LOAD CSV FILES
# ============================================
try:
    table1 = pd.read_csv(os.path.join(DATA_DIR, 'table1-checkpoint.csv'))
    table2 = pd.read_csv(os.path.join(DATA_DIR, 'table2-checkpoint.csv'))
    table3 = pd.read_csv(os.path.join(DATA_DIR, 'table3-checkpoint.csv'))

    # 3 tables merge karvo
    df_merged = pd.merge(table1, table2, on='StyleCode', how='inner')
    df = pd.merge(df_merged, table3, on='StyleCode', how='inner')

    # Duplicate column fix
    if 'ShoeName_y' in df.columns:
        df.drop(columns=['ShoeName_y'], inplace=True)
        df.rename(columns={'ShoeName_x': 'ShoeName'}, inplace=True)

    # Null values fill
    for col in ['Color1','Color2','Color3','Color4','Color5']:
        if col in df.columns:
            df[col].fillna('Unknown', inplace=True)

    print(f"✅ Data Loaded — {df.shape[0]} rows!")

except Exception as e:
    print(f"❌ Data Load Error: {e}")
    df = pd.DataFrame()

# ============================================
# LOAD ML MODELS
# ============================================
try:
    price_model   = joblib.load(os.path.join(MODELS_DIR, 'best_price_model.pkl'))
    rating_model  = joblib.load(os.path.join(MODELS_DIR, 'best_rating_model.pkl'))
    price_scaler  = joblib.load(os.path.join(MODELS_DIR, 'price_scaler.pkl'))
    rating_scaler = joblib.load(os.path.join(MODELS_DIR, 'rating_scaler.pkl'))
    print("✅ ML Models Loaded!")
except Exception as e:
    print(f"❌ Model Load Error: {e}")
    price_model = rating_model = price_scaler = rating_scaler = None

# ============================================
# ROUTES
# ============================================

# --- Home Page ---
@app.route('/')
def index():
    return render_template('index.html')

# --- Dashboard Page ---
@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

# --- Data Page ---
@app.route('/data')
def data_page():
    return render_template('data.html')

# --- SQL Page ---
@app.route('/sql')
def sql_page():
    return render_template('sql.html')

# --- Predict Page ---
@app.route('/predict')
def predict_page():
    return render_template('predict.html')

# ============================================
# API ROUTES
# ============================================

# --- Dashboard Data API ---
@app.route('/api/dashboard-data')
def dashboard_data():
    try:
        # Brand wise count
        brand_counts = df['Brand'].value_counts().to_dict()

        # Category wise count
        category_counts = df['Category'].value_counts().to_dict()

        # Avg price by brand
        avg_price_brand = df.groupby('Brand')['Price'].mean().round(2).to_dict()

        # Star rating distribution
        rating_dist = df['StarRating'].value_counts().sort_index().to_dict()

        # Price range data
        price_data = df['Price'].tolist()

        # Key stats
        stats = {
            'total_shoes'  : int(len(df)),
            'avg_price'    : round(float(df['Price'].mean()), 2),
            'avg_rating'   : round(float(df['StarRating'].mean()), 2),
            'top_brand'    : str(df['Brand'].value_counts().index[0]),
            'total_brands' : int(df['Brand'].nunique()),
        }

        return jsonify({
            'brand_counts'    : brand_counts,
            'category_counts' : category_counts,
            'avg_price_brand' : avg_price_brand,
            'rating_dist'     : rating_dist,
            'price_data'      : price_data,
            'stats'           : stats
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- All Data API ---
@app.route('/api/all-data')
def all_data():
    try:
        cols = ['ShoeName', 'Brand', 'Category', 'Price',
                'No_of_Colors', 'StarRating', 'Comfort',
                'Durability', 'StyleCode']
        
        available = [c for c in cols if c in df.columns]
        data = df[available].fillna('N/A').to_dict(orient='records')
        return jsonify({'data': data})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- SQL Query API ---
@app.route('/api/sql-query', methods=['POST'])
def run_sql():
    try:
        query_id = request.json.get('query_id', 1)

        queries = {
            1: {
                "title": "Men's Shoes with Prices",
                "sql": "SELECT ShoeName, Price FROM Table1 WHERE Category='Men' ORDER BY Price DESC"
            },
            2: {
                "title": "Colors per Category",
                "sql": "SELECT Category, SUM(No_of_Colors) as Total_Colors FROM Table1 GROUP BY Category"
            },
            3: {
                "title": "Most Expensive Men's Shoe",
                "sql": "SELECT ShoeName, Price, Brand FROM Table1 WHERE Category='Men' ORDER BY Price DESC LIMIT 1"
            },
            4: {
                "title": "Cheapest Women's Black Shoe",
                "sql": "SELECT t1.ShoeName, t1.Price FROM Table1 t1 JOIN Table2 t2 ON t1.StyleCode=t2.StyleCode WHERE t1.Category='Women' AND (t2.Color1='Black' OR t2.Color2='Black') ORDER BY t1.Price ASC LIMIT 1"
            },
            5: {
                "title": "Brand wise Men's Shoes",
                "sql": "SELECT ShoeName, Brand, Price FROM Table1 WHERE Category='Men' ORDER BY Brand"
            },
            6: {
                "title": "Size Count for All Styles",
                "sql": "SELECT StyleCode, Count_of_Sizes FROM Table2 ORDER BY Count_of_Sizes DESC"
            },
            7: {
                "title": "Styles with Colors",
                "sql": "SELECT StyleCode, Color1, Color2, Color3 FROM Table2"
            },
            8: {
                "title": "High Star Rating Products (4+)",
                "sql": "SELECT ShoeName, StarRating, Comfort FROM Table3 WHERE StarRating >= 4.0 ORDER BY StarRating DESC"
            },
            9: {
                "title": "Average Comfort per Product",
                "sql": "SELECT ShoeName, ROUND(AVG(Comfort),2) as Avg_Comfort FROM Table3 GROUP BY ShoeName ORDER BY Avg_Comfort DESC LIMIT 10"
            },
            10: {
                "title": "Durability Above 7",
                "sql": "SELECT ShoeName, Durability, StarRating FROM Table3 WHERE Durability > 7.0 ORDER BY Durability DESC"
            },
        }

        selected = queries.get(int(query_id), queries[1])

        # SQLite connection
        conn = sqlite3.connect(':memory:')
        table1.to_sql('Table1', conn, if_exists='replace', index=False)
        table2.to_sql('Table2', conn, if_exists='replace', index=False)
        table3.to_sql('Table3', conn, if_exists='replace', index=False)

        result = pd.read_sql_query(selected['sql'], conn)
        conn.close()

        return jsonify({
            'title'  : selected['title'],
            'sql'    : selected['sql'],
            'columns': list(result.columns),
            'rows'   : result.fillna('N/A').to_dict(orient='records')
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- Price Prediction API ---
@app.route('/api/predict-price', methods=['POST'])
def predict_price():
    try:
        data = request.json

        brand_map    = {'Nike':0,'Adidas':1,'Puma':2,
                        'Skechers':3,'Columbia':4,'Woodland':5}
        category_map = {'Men': 0, 'Women': 1}

        features = np.array([[
            float(data.get('no_of_colors', 3)),
            float(data.get('count_of_sizes', 8)),
            float(data.get('reviews', 100)),
            float(data.get('size', 9)),
            float(data.get('comfort', 7)),
            float(data.get('durability', 7)),
            float(category_map.get(data.get('category','Men'), 0)),
            float(brand_map.get(data.get('brand','Nike'), 0))
        ]])

        scaled   = price_scaler.transform(features)
        pred     = price_model.predict(scaled)[0]

        return jsonify({
            'predicted_price': round(float(pred), 2),
            'status'         : 'success'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# --- Star Rating Prediction API ---
@app.route('/api/predict-rating', methods=['POST'])
def predict_rating():
    try:
        data = request.json

        brand_map    = {'Nike':0,'Adidas':1,'Puma':2,
                        'Skechers':3,'Columbia':4,'Woodland':5}
        category_map = {'Men': 0, 'Women': 1}
        rating_labels = {0:'Average', 1:'Excellent', 2:'Good', 3:'Poor'}

        features = np.array([[
            float(data.get('no_of_colors', 3)),
            float(data.get('count_of_sizes', 8)),
            float(data.get('reviews', 100)),
            float(data.get('size', 9)),
            float(data.get('comfort', 7)),
            float(data.get('durability', 7)),
            float(category_map.get(data.get('category','Men'), 0)),
            float(brand_map.get(data.get('brand','Nike'), 0))
        ]])

        scaled = rating_scaler.transform(features)
        pred   = rating_model.predict(scaled)[0]
        label  = rating_labels.get(int(pred), 'Good')

        return jsonify({
            'predicted_rating': label,
            'rating_code'     : int(pred),
            'status'          : 'success'
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================
# RUN APP
# ============================================
if __name__ == '__main__':
    app.run(debug=True, port=5000)