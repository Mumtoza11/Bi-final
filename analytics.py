import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

try:
    from statsmodels.tsa.holtwinters import ExponentialSmoothing
    from statsmodels.tsa.arima.model import ARIMA
except ImportError:
    print("⚠️ statsmodels o'rnatilmagan. `pip install statsmodels` bilan o'rnating.")

class CrowdAnalytics:
    def __init__(self, data_file="data_log.csv"):
        self.data_file = data_file
        self.df = None
        self.load_data()

    def load_data(self):
        try:
            self.df = pd.read_csv(self.data_file)
            if not self.df.empty:
                self.df['Timestamp'] = pd.to_datetime(self.df['Timestamp'])
                if 'Vehicles' in self.df.columns and 'People' not in self.df.columns:
                    self.df = self.df.rename(columns={'Vehicles': 'People'})
                self.df = self.df.sort_values('Timestamp')
        except Exception as e:
            print(f"⚠️ Ma'lumot yuklashda xatolik: {e}")
            self.df = pd.DataFrame(columns=["Timestamp", "People"])

    # CROWD COUNTING & DENSITY
    def get_crowd_density(self, window_minutes=30):
        if self.df.empty:
            return 0, 0, 0

        recent_data = self.df.tail(int(window_minutes / 10) or 1)
        if recent_data.empty:
            return 0, 0, 0

        density = recent_data['People'].mean()
        peak = recent_data['People'].max()
        current = recent_data['People'].iloc[-1] if len(recent_data) > 0 else 0

        return current, density, peak

    def get_crowd_level(self, current_people, threshold_low=50, threshold_high=150):
        if current_people < threshold_low:
            return "📉 PAST", "#2ecc71"
        elif current_people < threshold_high:
            return "📊 NORMAL", "#3498db"
        else:
            return "⚠️ CROWDED", "#e74c3c"

    # ANOMALY DETECTION
    def detect_anomalies(self, sensitivity=2.0):
        if len(self.df) < 5:
            return pd.DataFrame()

        data = self.df['People'].values
        mean = np.mean(data)
        std = np.std(data)

        threshold = mean + (sensitivity * std)
        anomalies = self.df[self.df['People'] > threshold].copy()

        return anomalies

    def get_anomaly_score(self, window=5):
        if len(self.df) < window:
            return 0

        recent = self.df['People'].tail(window).values
        mean = np.mean(self.df['People'])
        std = np.std(self.df['People'])

        if std == 0:
            return 0

        z_score = abs((recent[-1] - mean) / std)
        return min(z_score, 5.0)

    # PREDICTIVE ANALYTICS
    def forecast_crowd(self, hours_ahead=2):
        if len(self.df) < 10:
            return None

        try:
            data = self.df['People'].values

            if len(data) < 4:
                last_val = data[-1] if len(data) > 0 else 0
                return pd.DataFrame({
                    'Hour': range(1, hours_ahead + 1),
                    'Forecast': [last_val] * hours_ahead,
                    'Lower': [last_val * 0.8] * hours_ahead,
                    'Upper': [last_val * 1.2] * hours_ahead
                })

            model = ExponentialSmoothing(data, trend='add', seasonal=None, seasonal_periods=4)
            result = model.fit()

            forecast_steps = hours_ahead * 6  # 10-minute intervals = 6 per hour
            forecast = result.forecast(steps=forecast_steps)
            forecast_values = np.asarray(forecast)

            forecast_df = pd.DataFrame({
                'Hour': np.arange(1, len(forecast_values) + 1) / 6,
                'Forecast': forecast_values,
                'Lower': np.clip(forecast_values * 0.85, a_min=0, a_max=None),
                'Upper': forecast_values * 1.15
            })

            return forecast_df
        except Exception as e:
            print(f"⚠️ Bashoratlashda xatolik: {e}")
            return None

    # STATISTICS & KPIs
    def get_statistics(self):
        if self.df.empty:
            return {
                'total': 0, 'avg': 0, 'max': 0, 'min': 0,
                'std': 0, 'count': 0, 'peak_hour': 'N/A', 'trend': 0
            }

        data = self.df['People']

        stats = {
            'total': int(data.sum()),
            'avg': float(data.mean()),
            'max': int(data.max()),
            'min': int(data.min()),
            'std': float(data.std()),
            'count': len(self.df)
        }

        # Peak hour
        if len(self.df) > 0:
            peak_idx = data.idxmax()
            stats['peak_hour'] = self.df.iloc[peak_idx]['Timestamp'].strftime("%H:%M")

        # Trend (comparing last vs first half)
        if len(data) > 2:
            mid = len(data) // 2
            first_half_avg = data.iloc[:mid].mean()
            second_half_avg = data.iloc[mid:].mean()
            stats['trend'] = ((second_half_avg - first_half_avg) / first_half_avg * 100) if first_half_avg > 0 else 0
        else:
            stats['trend'] = 0

        return stats

    # HEATMAP DATA
    def get_hourly_distribution(self):
        if self.df.empty:
            return pd.DataFrame()

        df_copy = self.df.copy()
        df_copy['Hour'] = df_copy['Timestamp'].dt.hour
        hourly = df_copy.groupby('Hour')['People'].agg(['sum', 'mean', 'max', 'count']).reset_index()
        hourly.columns = ['Hour', 'Total', 'Average', 'Peak', 'Records']

        return hourly

    def get_risk_score(self):
        anomaly_score = self.get_anomaly_score()
        current, density, peak = self.get_crowd_density()

        if self.df.empty:
            return 0

        threshold = self.df['People'].mean() + (2 * self.df['People'].std())
        current_risk = min(100, (current / threshold * 100)) if threshold > 0 else 0

        total_score = (anomaly_score * 0.3 + current_risk * 0.7)

        return min(100, total_score)

def generate_ai_insights(analytics):
    """Maşinalı ta'lim asosidagi tahlil"""
    stats = analytics.get_statistics()
    current, density, peak = analytics.get_crowd_density()
    anomaly_score = analytics.get_anomaly_score()
    risk_score = analytics.get_risk_score()

    insights = []

    if stats['trend'] > 15:
        insights.append("📈 Transport vositalari soni o'smoqda")
    elif stats['trend'] < -15:
        insights.append("📉 Transport vositalari soni kamaymoqda")

    if risk_score > 70:
        insights.append("⚠️ YUQORI RISK: G'ayrioddiy transport oqimi aniqlandi")
    elif risk_score > 40:
        insights.append("⚡ O'RTACHA RISK: Qo'shimcha kuzatuv talab etiladi")

    if anomaly_score > 3:
        insights.append("🚨 ANOMALIYA: Kutilmagan ko'payish yoki kamayish aniqlandi")

    if peak > stats['avg'] * 1.5:
        insights.append(f"🚗 PIK: {peak} ta transport vositasi (o'rtacha {stats['avg']:.0f} dan ko'p)")

    if not insights:
        insights.append("✅ Barcha ko'rsatkichlar normal")

    return insights
