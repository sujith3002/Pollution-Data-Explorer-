from flask import Flask, render_template, request, redirect, url_for
import csv
from statistics import mean, median, variance
from datetime import datetime
import os

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

data = []
pollutants = ['PM2.5', 'PM10', 'CO', 'NO2', 'SO2', 'Ozone']

def load_data(filepath):
    global data
    try:
        with open(filepath, 'r', newline='') as file:
            reader = csv.DictReader(file)
            data = [row for row in reader]
        return True
    except FileNotFoundError:
        return False

def calculate_summary_statistics():
    statistics = {}
    for pollutant in pollutants:
        values = [float(row[pollutant]) for row in data if row[pollutant]]
        if values:
            statistics[pollutant] = {
                'mean': round(mean(values), 2),
                'median': round(median(values), 2),
                'variance': round(variance(values), 2) if len(values) > 1 else 0
            }
    return statistics

def analyze_aqi_categories():
    categories = {
        'Good': (0, 50),
        'Moderate': (51, 100),
        'Poor': (101, 200),
        'Very Poor': (201, 300),
        'Severe': (301, float('inf'))
    }
    category_counts = {cat: 0 for cat in categories}
    total_readings = 0
    for row in data:
        try:
            pm25 = float(row['PM2.5'])
            total_readings += 1
            for category, (low, high) in categories.items():
                if low <= pm25 <= high:
                    category_counts[category] += 1
                    break
        except (ValueError, KeyError):
            continue
    return {cat: round((count / total_readings) * 100, 1) for cat, count in category_counts.items()}

def analyze_seasonal_patterns():
    seasons = {'Winter': [12, 1, 2], 'Spring': [3, 4, 5], 'Summer': [6, 7, 8], 'Autumn': [9, 10, 11]}
    seasonal_data = {season: {p: [] for p in pollutants} for season in seasons}
    for row in data:
        try:
            date = datetime.strptime(row['timestamp'], '%Y-%m-%d %H:%M:%S')
            month = date.month
            for season, months in seasons.items():
                if month in months:
                    for pollutant in pollutants:
                        try:
                            seasonal_data[season][pollutant].append(float(row[pollutant]))
                        except (ValueError, KeyError):
                            continue
                    break
        except (ValueError, KeyError):
            continue
    return {season: {p: round(mean(values), 2) if values else None for p, values in poll_data.items()} for season, poll_data in seasonal_data.items()}

def generate_recommendations():
    try:
        pm25_values = [(datetime.strptime(row['timestamp'], '%Y-%m-%d %H:%M:%S'), float(row['PM2.5'])) for row in data if row.get('PM2.5') and row.get('timestamp')]
        if pm25_values:
            max_pollution = max(pm25_values, key=lambda x: x[1])
            return {
                'peak_time': max_pollution[0].strftime('%Y-%m-%d %H:%M'),
                'peak_value': round(max_pollution[1], 2),
                'suggestions': [
                    "Monitor and control vehicular emissions during peak hours",
                    "Implement dust control measures at construction sites",
                    "Promote use of public transportation",
                    "Enhance green cover in highly polluted areas"
                ]
            }
    except (ValueError, KeyError):
        return None

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        if 'file' not in request.files:
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            return redirect(request.url)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(filepath)
        if load_data(filepath):
            return redirect(url_for('results'))
    return render_template('index.html')

@app.route('/results')
def results():
    stats = calculate_summary_statistics()
    aqi = analyze_aqi_categories()
    seasonal = analyze_seasonal_patterns()
    recommendations = generate_recommendations()
    return render_template('results.html', stats=stats, aqi=aqi, seasonal=seasonal, recommendations=recommendations)

if __name__ == '__main__':
    app.run(debug=True)
