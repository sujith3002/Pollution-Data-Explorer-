import csv
from statistics import mean, median, mode, variance
from datetime import datetime

class PollutionAnalyzer:
    def __init__(self):
        self.data = []
        self.pollutants = ['PM2.5', 'PM10', 'CO', 'NO2', 'SO2', 'Ozone']
        
    def load_data(self, filename):
        """Load pollution data from CSV file"""
        print("Loading data from:", filename)
        try:
            with open(filename, 'r', newline='') as file:
                reader = csv.DictReader(file)
                self.data = [row for row in reader]
            print(f"Successfully loaded {len(self.data)} records")
            return True
        except FileNotFoundError:
            print("Error: Data file not found")
            return False
        except Exception as e:
            print(f"Error loading data: {str(e)}")
            return False

    def calculate_summary_statistics(self):
        """Calculate basic statistics for each pollutant"""
        print("\nSummary Statistics:")
        print("-" * 50)
        
        for pollutant in self.pollutants:
            values = [float(row[pollutant]) for row in self.data if row[pollutant]]
            if values:
                stats = {
                    'mean': mean(values),
                    'median': median(values),
                    'variance': variance(values) if len(values) > 1 else 0
                }
                print(f"\n{pollutant}:")
                print(f"  Mean: {stats['mean']:.2f}")
                print(f"  Median: {stats['median']:.2f}")
                print(f"  Variance: {stats['variance']:.2f}")

    def analyze_aqi_categories(self):
        """Analyze AQI categories based on PM2.5 levels"""
        print("\nAQI Category Analysis (based on PM2.5):")
        print("-" * 50)
        
        categories = {
            'Good': (0, 50),
            'Moderate': (51, 100),
            'Poor': (101, 200),
            'Very Poor': (201, 300),
            'Severe': (301, float('inf'))
        }
        
        category_counts = {cat: 0 for cat in categories}
        total_readings = 0
        
        for row in self.data:
            try:
                pm25 = float(row['PM2.5'])
                total_readings += 1
                for category, (low, high) in categories.items():
                    if low <= pm25 <= high:
                        category_counts[category] += 1
                        break
            except (ValueError, KeyError):
                continue
        
        if total_readings > 0:
            print("\nPercentage of time in each AQI category:")
            for category, count in category_counts.items():
                percentage = (count / total_readings) * 100
                print(f"{category}: {percentage:.1f}%")

    def analyze_seasonal_patterns(self):
        """Analyze seasonal variations in pollution levels"""
        print("\nSeasonal Analysis:")
        print("-" * 50)
        
        seasons = {
            'Winter': [12, 1, 2],
            'Spring': [3, 4, 5],
            'Summer': [6, 7, 8],
            'Autumn': [9, 10, 11]
        }
        
        seasonal_data = {season: {p: [] for p in self.pollutants} 
                        for season in seasons}
        
        for row in self.data:
            try:
                date = datetime.strptime(row['timestamp'], '%Y-%m-%d %H:%M:%S')
                month = date.month
                
                for season, months in seasons.items():
                    if month in months:
                        for pollutant in self.pollutants:
                            try:
                                value = float(row[pollutant])
                                seasonal_data[season][pollutant].append(value)
                            except (ValueError, KeyError):
                                continue
                        break
            except (ValueError, KeyError):
                continue
        
        print("\nSeasonal Averages:")
        for season, pollutant_data in seasonal_data.items():
            print(f"\n{season}:")
            for pollutant, values in pollutant_data.items():
                if values:
                    avg = mean(values)
                    print(f"  {pollutant}: {avg:.2f}")

    def generate_recommendations(self):
        """Generate recommendations based on analysis"""
        print("\nRecommendations:")
        print("-" * 50)
        
        try:
            pm25_values = [(datetime.strptime(row['timestamp'], '%Y-%m-%d %H:%M:%S'),
                           float(row['PM2.5'])) for row in self.data 
                          if row.get('PM2.5') and row.get('timestamp')]
            
            if pm25_values:
                max_pollution = max(pm25_values, key=lambda x: x[1])
                print(f"\n1. Peak Pollution Times:")
                print(f"   - Highest PM2.5 level ({max_pollution[1]:.2f}) "
                      f"recorded on {max_pollution[0].strftime('%Y-%m-%d %H:%M')}")
                
                print("\n2. General Recommendations:")
                print("   - Monitor and control vehicular emissions during peak hours")
                print("   - Implement dust control measures at construction sites")
                print("   - Promote use of public transportation")
                print("   - Enhance green cover in highly polluted areas")
        except (ValueError, KeyError):
            print("Unable to generate time-based recommendations due to data format issues")

def main():
    analyzer = PollutionAnalyzer()
    
    print("Delhi Air Pollution Analysis")
    print("=" * 50)
    
    if not analyzer.load_data('delhi_pollution_data.csv'):
        print("\nPlease ensure you have a CSV file named 'delhi_pollution_data.csv' "
              "with the following columns:")
        print("timestamp, PM2.5, PM10, CO, NO2, SO2, Ozone")
        return
    
    analyzer.calculate_summary_statistics()
    analyzer.analyze_aqi_categories()
    analyzer.analyze_seasonal_patterns()
    analyzer.generate_recommendations()

if __name__ == "__main__":
    main()