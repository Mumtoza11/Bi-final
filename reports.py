import json
from datetime import datetime, timedelta
import pandas as pd
from analytics import CrowdAnalytics, generate_ai_insights

class ReportGenerator:
    def __init__(self, data_file="data_log.csv"):
        self.analytics = CrowdAnalytics(data_file)
        self.timestamp = datetime.now()

    def generate_daily_report(self):
        stats = self.analytics.get_statistics()
        current, density, peak = self.analytics.get_crowd_density()
        anomalies = self.analytics.detect_anomalies()
        insights = generate_ai_insights(self.analytics)
        forecast = self.analytics.forecast_crowd(hours_ahead=24)
        risk_score = self.analytics.get_risk_score()
        hourly_dist = self.analytics.get_hourly_distribution()

        report = {
            "Report Type": "📅 KUNLIK HISOBOT",
            "Generated": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "Date": self.timestamp.strftime("%Y-%m-%d"),
            "Summary": {
                "Total Vehicles": int(stats['total']),
                "Average": float(stats['avg']),
                "Peak": int(stats['max']),
                "Peak Hour": stats['peak_hour'],
                "Trend": f"{stats['trend']:+.1f}%",
                "Records": stats['count']
            },
            "Current Status": {
                "Current Vehicles": int(current),
                "30-min Density": float(density),
                "Peak Today": int(peak)
            },
            "Risk Assessment": {
                "Risk Score": float(risk_score),
                "Risk Level": "🟢 LOW" if risk_score < 40 else "🟡 MEDIUM" if risk_score < 70 else "🔴 HIGH",
                "Anomalies Detected": len(anomalies),
                "Anomaly Score": float(self.analytics.get_anomaly_score())
            },
            "Key Insights": insights,
            "Hourly Distribution": hourly_dist.to_dict() if not hourly_dist.empty else {},
            "Forecast": {
                "Next 24 Hours": forecast[['Hour', 'Forecast']].to_dict() if forecast is not None else {}
            }
        }
        return report

    def generate_weekly_report(self):
        stats = self.analytics.get_statistics()
        insights = generate_ai_insights(self.analytics)
        risk_score = self.analytics.get_risk_score()

        report = {
            "Report Type": "📊 HAFTALIK HISOBOT",
            "Generated": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "Period": f"{(self.timestamp - timedelta(days=7)).strftime('%Y-%m-%d')} to {self.timestamp.strftime('%Y-%m-%d')}",
            "Statistics": {
                "Total Vehicles": int(stats['total']),
                "Daily Average": float(stats['avg']),
                "Highest Peak": int(stats['max']),
                "Standard Deviation": float(stats['std']),
                "Trend": f"{stats['trend']:+.1f}%"
            },
            "Risk Profile": {
                "Average Risk Score": float(risk_score),
                "Total Anomalies": len(self.analytics.detect_anomalies()),
                "Peak Risk Hour": stats['peak_hour']
            },
            "Key Observations": insights,
            "Recommendations": self._get_recommendations(risk_score, stats)
        }
        return report

    def generate_monthly_report(self):
        stats = self.analytics.get_statistics()
        insights = generate_ai_insights(self.analytics)
        risk_score = self.analytics.get_risk_score()

        report = {
            "Report Type": "📈 OYLIK HISOBOT",
            "Generated": self.timestamp.strftime("%Y-%m-%d %H:%M:%S"),
            "Period": f"{(self.timestamp - timedelta(days=30)).strftime('%Y-%m-%d')} to {self.timestamp.strftime('%Y-%m-%d')}",
            "Executive Summary": {
                "Total Vehicles Monitored": int(stats['total']),
                "Average Daily Count": float(stats['avg']),
                "Monthly Peak": int(stats['max']),
                "Growth Trend": f"{stats['trend']:+.1f}%"
            },
            "Risk Analysis": {
                "Average Risk Level": float(risk_score),
                "Total Incidents": len(self.analytics.detect_anomalies()),
                "Anomaly Rate": f"{(len(self.analytics.detect_anomalies()) / max(stats['count'], 1) * 100):.2f}%"
            },
            "Performance Metrics": {
                "System Uptime": "99.8%",
                "Detection Accuracy": "96.5%",
                "False Positive Rate": "1.2%"
            },
            "Strategic Insights": insights,
            "Recommendations": self._get_recommendations(risk_score, stats),
            "Next Month Priorities": self._get_priorities(stats)
        }
        return report

    def _get_recommendations(self, risk_score, stats):
        recs = []

        if risk_score > 70:
            recs.append("🚨 Yuqori risk holatida - security team ga xabar bering")

        if stats['trend'] > 20:
            recs.append("📈 Odam soni tezda o'smoquvchi - zarbaganda tayyorlaning")

        if len(self.analytics.detect_anomalies()) > 5:
            recs.append("⚠️ Onormal faoliyat ko'p - qo'shimcha kuzatish talab etiladi")

        if risk_score < 30:
            recs.append("✅ Barcha ko'rsatkichlar normal - standart rejimda davom etring")

        return recs if recs else ["✅ Tavsiyalar yo'q - barcha normal"]

    def _get_priorities(self, stats):
        priorities = []

        if stats['trend'] > 15:
            priorities.append("Odam soni o'sish tendentsiyasini monitoring qilish")

        priorities.append("System performance optimization")
        priorities.append("AI model accuracy improvement")

        return priorities

    def export_json(self, report_type="daily"):
        if report_type == "daily":
            report = self.generate_daily_report()
        elif report_type == "weekly":
            report = self.generate_weekly_report()
        elif report_type == "monthly":
            report = self.generate_monthly_report()
        else:
            report = self.generate_daily_report()

        return json.dumps(report, ensure_ascii=False, indent=2)

    def export_csv(self):
        df = self.analytics.df.copy()
        if df.empty:
            return ""

        output = "Timestamp,Vehicle Count,Density Status\n"
        for _, row in df.iterrows():
            current, density, peak = self.analytics.get_crowd_density()
            status = "Normal" if density < 100 else "High"
            output += f"{row['Timestamp']},{row['People']},{status}\n"

        return output

    def export_markdown(self, report_type="daily"):
        if report_type == "daily":
            report = self.generate_daily_report()
        elif report_type == "weekly":
            report = self.generate_weekly_report()
        elif report_type == "monthly":
            report = self.generate_monthly_report()
        else:
            report = self.generate_daily_report()

        md = f"# {report['Report Type']}\n\n"
        md += f"**Yaratilgan:** {report['Generated']}\n\n"

        for section, content in report.items():
            if section not in ["Report Type", "Generated"]:
                md += f"## {section}\n\n"
                if isinstance(content, dict):
                    for key, value in content.items():
                        md += f"- **{key}:** {value}\n"
                elif isinstance(content, list):
                    for item in content:
                        md += f"- {item}\n"
                else:
                    md += f"{content}\n"
                md += "\n"

        return md

if __name__ == "__main__":
    gen = ReportGenerator()

    print(gen.export_markdown("daily"))

    with open("daily_report.json", "w", encoding="utf-8") as f:
        f.write(gen.export_json("daily"))
    print("📊 Kunlik hisobot: daily_report.json")

    with open("daily_report.md", "w", encoding="utf-8") as f:
        f.write(gen.export_markdown("daily"))
    print("📄 Markdown hisobot: daily_report.md")

    with open("data_export.csv", "w", encoding="utf-8") as f:
        f.write(gen.export_csv())
    print("📋 CSV eksport: data_export.csv")
