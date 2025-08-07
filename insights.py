from models import Activity
from datetime import datetime, timedelta
from sqlalchemy import func

def get_weekly_summary(user_id, db):
    today = datetime.today().date()
    week_ago = today - timedelta(days=7)
    activities = Activity.query.filter(
        Activity.user_id == user_id,
        Activity.date >= week_ago
    ).all()
    total = sum(a.co2_emission for a in activities)
    return total, activities

def get_monthly_summary(user_id, db):
    today = datetime.today().date()
    month_ago = today - timedelta(days=30)
    activities = Activity.query.filter(
        Activity.user_id == user_id,
        Activity.date >= month_ago
    ).all()
    total = sum(a.co2_emission for a in activities)
    return total, activities

def get_suggestions(total_weekly):
    if total_weekly > 100:
        return "Try to reduce car usage or switch to public transport."
    elif total_weekly > 50:
        return "Good job! Consider reducing electricity usage."
    else:
        return "Excellent! Keep up the low emissions."