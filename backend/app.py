from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
import pandas as pd
import numpy as np
import sqlite3
import joblib
import os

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
    df        = pd.merge(df_merged, table3, on='StyleCode', how='inner')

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
    table1 = table2 = table3 = pd.DataFrame()
    df = pd.DataFrame()

# ============================================
# LOAD ML MODELS — SAFE LOADING
# ============================================
price_model   = None
rating_model  = None
price_scaler  = None
rating_scaler = None

try:
    price_model = joblib.load(
        os.path.join(MODELS_DIR, 'best_price_model.pkl')
    )
    print("✅ Price Model Loaded!")
except Exception as e:
    print(f"❌ Price Model Error: {e}")

try:
    rating_model = joblib.load(
        os.path.join(MODELS_DIR, 'best_rating_model.pkl')
    )
    print("✅ Rating Model Loaded!")
except Exception as e:
    print(f"❌ Rating Model Error: {e}")

try:
    price_scaler = joblib.load(
        os.path.join(MODELS_DIR, 'price_scaler.pkl')
    )
    print("✅ Price Scaler Loaded!")
except Exception as e:
    print(f"❌ Price Scaler Error: {e}")

try:
    rating_scaler = joblib.load(
        os.path.join(MODELS_DIR, 'rating_scaler.pkl')
    )
    print("✅ Rating Scaler Loaded!")
except Exception as e:
    print(f"❌ Rating Scaler Error: {e}")

# ============================================
# HELPER — Fallback Price Prediction
# ============================================
def fallback_price(data):
    base = {
        'Nike'    : 150,
        'Adidas'  : 140,
        'Puma'    : 110,
        'Skechers': 80,
        'Columbia': 120,
        'Woodland': 90
    }
    comfort   = float(data.get('comfort', 7))
    durability= float(data.get('durability', 7))
    brand     = data.get('brand', 'Nike')
    predicted = base.get(brand, 100) + \
                (comfort - 7) * 8 + \
                (durability - 7) * 5
    return round(predicted, 2)

# ============================================
# HELPER — Fallback Rating Prediction
# ============================================
def fallback_rating(data):
    comfort    = float(data.get('comfort', 7))
    durability = float(data.get('durability', 7))
    avg        = (comfort + durability) / 2

    if avg >= 8.5:
        return 'Excellent'
    elif avg >= 7.0:
        return 'Good'
    elif avg >= 5.5:
        return 'Average'
    else:
        return 'Poor'

# ============================================
# ROUTES — Pages
# ============================================

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/dashboard')
def dashboard():
    return render_template('dashboard.html')

@app.route('/data')
def data_page():
    return render_template('data.html')

@app.route('/sql')
def sql_page():
    return render_template('sql.html')

@app.route('/predict')
def predict_page():
    return render_template('predict.html')

# ============================================
# API — Dashboard Data
# ============================================
@app.route('/api/dashboard-data')
def dashboard_data():
    try:
        if df.empty:
            return jsonify({'error': 'No data available'}), 500

        brand_counts    = df['Brand'].value_counts().to_dict()
        category_counts = df['Category'].value_counts().to_dict()
        avg_price_brand = df.groupby('Brand')['Price']\
                            .mean().round(2).to_dict()
        rating_dist     = df['StarRating']\
                            .value_counts().sort_index().to_dict()
        price_data      = df['Price'].tolist()

        stats = {
            'total_shoes' : int(len(df)),
            'avg_price'   : round(float(df['Price'].mean()), 2),
            'avg_rating'  : round(float(df['StarRating'].mean()), 2),
            'top_brand'   : str(df['Brand'].value_counts().index[0]),
            'total_brands': int(df['Brand'].nunique()),
        }

        return jsonify({
            'brand_counts'   : brand_counts,
            'category_counts': category_counts,
            'avg_price_brand': avg_price_brand,
            'rating_dist'    : rating_dist,
            'price_data'     : price_data,
            'stats'          : stats
        })

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================
# API — All Data
# ============================================
@app.route('/api/all-data')
def all_data():
    try:
        if df.empty:
            return jsonify({'data': []})

        cols = [
            'ShoeName', 'Brand', 'Category', 'Price',
            'No_of_Colors', 'StarRating', 'Comfort',
            'Durability', 'StyleCode'
        ]
        available = [c for c in cols if c in df.columns]
        data = df[available].fillna('N/A').to_dict(orient='records')
        return jsonify({'data': data})

    except Exception as e:
        return jsonify({'error': str(e)}), 500

# ============================================
# API — SQL Query
# ============================================
@app.route('/api/sql-query', methods=['POST'])
def run_sql():
    try:
        query_id = request.json.get('query_id', 1)

        queries = {
            1: {
                "title": "Men's Shoes with Prices",
                "sql"  : """SELECT ShoeName, Price
                            FROM Table1
                            WHERE Category='Men'
                            ORDER BY Price DESC"""
            },
            2: {
                "title": "Colors per Category",
                "sql"  : """SELECT Category,
                            SUM(No_of_Colors) as Total_Colors
                            FROM Table1
                            GROUP BY Category"""
            },
            3: {
                "title": "Most Expensive Men's Shoe",
                "sql"  : """SELECT ShoeName, Price, Brand
                            FROM Table1
                            WHERE Category='Men'
                            ORDER BY Price DESC
                            LIMIT 1"""
            },
            4: {
                "title": "Cheapest Women's Black Shoe",
                "sql"  : """SELECT t1.ShoeName, t1.Price
                            FROM Table1 t1
                            JOIN Table2 t2
                            ON t1.StyleCode = t2.StyleCode
                            WHERE t1.Category = 'Women'
                            AND (t2.Color1='Black'
                              OR t2.Color2='Black'
                              OR t2.Color3='Black')
                            ORDER BY t1.Price ASC
                            LIMIT 1"""
            },
            5: {
                "title": "Brand wise Men's Shoes",
                "sql"  : """SELECT ShoeName, Brand, Price
                            FROM Table1
                            WHERE Category='Men'
                            ORDER BY Brand"""
            },
            6: {
                "title": "Size Count for All Styles",
                "sql"  : """SELECT StyleCode, Count_of_Sizes
                            FROM Table2
                            ORDER BY Count_of_Sizes DESC"""
            },
            7: {
                "title": "Styles with Colors",
                "sql"  : """SELECT StyleCode,
                            Color1, Color2, Color3
                            FROM Table2"""
            },
            8: {
                "title": "High Star Rating Products (4+)",
                "sql"  : """SELECT ShoeName,
                            StarRating, Comfort
                            FROM Table3
                            WHERE StarRating >= 4.0
                            ORDER BY StarRating DESC"""
            },
            9: {
                "title": "Average Comfort per Product",
                "sql"  : """SELECT ShoeName,
                            ROUND(AVG(Comfort),2) as Avg_Comfort
                            FROM Table3
                            GROUP BY ShoeName
                            ORDER BY Avg_Comfort DESC
                            LIMIT 10"""
            },
            10: {
                "title": "Durability Above 7",
                "sql"  : """SELECT ShoeName,
                            Durability, StarRating
                            FROM Table3
                            WHERE Durability > 7.0
                            ORDER BY Durability DESC"""
            },
        }

        selected = queries.get(int(query_id), queries[1])

        # In-memory SQLite
        conn = sqlite3.connect(':memory:')
        if not table1.empty:
            table1.to_sql('Table1', conn,
                          if_exists='replace', index=False)
        if not table2.empty:
            table2.to_sql('Table2', conn,
                          if_exists='replace', index=False)
        if not table3.empty:
            table3.to_sql('Table3', conn,
                          if_exists='replace', index=False)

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

# ============================================
# API — Price Prediction
# ============================================
@app.route('/api/predict-price', methods=['POST'])
def predict_price():
    try:
        data = request.json

        brand_map = {
            'Nike'    : 0,
            'Adidas'  : 1,
            'Puma'    : 2,
            'Skechers': 3,
            'Columbia': 4,
            'Woodland': 5
        }
        category_map = {'Men': 0, 'Women': 1}

        features = np.array([[
            float(data.get('no_of_colors',   3)),
            float(data.get('count_of_sizes', 8)),
            float(data.get('reviews',        100)),
            float(data.get('size',           9)),
            float(data.get('comfort',        7)),
            float(data.get('durability',     7)),
            float(category_map.get(
                data.get('category', 'Men'), 0
            )),
            float(brand_map.get(
                data.get('brand', 'Nike'), 0
            ))
        ]])

        # Model available che?
        if price_model is None or price_scaler is None:
            predicted = fallback_price(data)
            return jsonify({
                'predicted_price': predicted,
                'status'         : 'fallback'
            })

        scaled = price_scaler.transform(features)
        pred   = price_model.predict(scaled)[0]

        return jsonify({
            'predicted_price': round(float(pred), 2),
            'status'         : 'success'
        })

    except Exception as e:
        # Error aave to fallback use karo
        try:
            predicted = fallback_price(request.json or {})
            return jsonify({
                'predicted_price': predicted,
                'status'         : 'fallback'
            })
        except:
            return jsonify({'error': str(e)}), 500

# ============================================
# API — Star Rating Prediction
# ============================================
@app.route('/api/predict-rating', methods=['POST'])
def predict_rating():
    try:
        data = request.json

        brand_map = {
            'Nike'    : 0,
            'Adidas'  : 1,
            'Puma'    : 2,
            'Skechers': 3,
            'Columbia': 4,
            'Woodland': 5
        }
        category_map  = {'Men': 0, 'Women': 1}
        rating_labels = {
            0: 'Average',
            1: 'Excellent',
            2: 'Good',
            3: 'Poor'
        }

        features = np.array([[
            float(data.get('no_of_colors',   3)),
            float(data.get('count_of_sizes', 8)),
            float(data.get('reviews',        100)),
            float(data.get('size',           9)),
            float(data.get('comfort',        7)),
            float(data.get('durability',     7)),
            float(category_map.get(
                data.get('category', 'Men'), 0
            )),
            float(brand_map.get(
                data.get('brand', 'Nike'), 0
            ))
        ]])

        # Model available che?
        if rating_model is None or rating_scaler is None:
            label = fallback_rating(data)
            return jsonify({
                'predicted_rating': label,
                'rating_code'     : 2,
                'status'          : 'fallback'
            })

        scaled = rating_scaler.transform(features)
        pred   = rating_model.predict(scaled)[0]
        label  = rating_labels.get(int(pred), 'Good')

        return jsonify({
            'predicted_rating': label,
            'rating_code'     : int(pred),
            'status'          : 'success'
        })

    except Exception as e:
        # Error aave to fallback use karo
        try:
            label = fallback_rating(request.json or {})
            return jsonify({
                'predicted_rating': label,
                'rating_code'     : 2,
                'status'          : 'fallback'
            })
        except:
            return jsonify({'error': str(e)}), 500

# ============================================
# RUN APP
# ============================================
if __name__ == '__main__':
    port = int(os.environ.get('PORT', 5000))
    app.run(debug=False, host='0.0.0.0', port=port)