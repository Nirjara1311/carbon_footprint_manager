from flask import Flask, render_template, redirect, url_for, request, flash
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Activity
from utils import calculate_co2, parse_date
from insights import get_weekly_summary, get_monthly_summary, get_suggestions
import plotly.graph_objs as go
import plotly
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
db.init_app(app)

login_manager = LoginManager()
login_manager.login_view = 'login'
login_manager.init_app(app)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return redirect(url_for('register'))
        hashed_pw = generate_password_hash(password)
        user = User(username=username, password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            login_user(user)
            return redirect(url_for('dashboard'))
        flash('Invalid credentials')
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    total_weekly, activities = get_weekly_summary(current_user.id, db)
    total_monthly, _ = get_monthly_summary(current_user.id, db)
    suggestion = get_suggestions(total_weekly)
    # Prepare data for Plotly
    dates = [a.date.strftime('%Y-%m-%d') for a in activities]
    emissions = [a.co2_emission for a in activities]
    bar = go.Bar(x=dates, y=emissions)
    graphJSON = json.dumps([bar], cls=plotly.utils.PlotlyJSONEncoder)
    return render_template('dashboard.html', total_weekly=total_weekly, total_monthly=total_monthly,
                           suggestion=suggestion, graphJSON=graphJSON)

@app.route('/add_activity', methods=['GET', 'POST'])
@login_required
def add_activity():
    if request.method == 'POST':
        activity_type = request.form['activity_type']
        value = float(request.form['value'])
        unit = request.form['unit']
        date = parse_date(request.form['date'])
        co2 = calculate_co2(activity_type, value)
        activity = Activity(
            activity_type=activity_type,
            value=value,
            unit=unit,
            date=date,
            user_id=current_user.id,
            co2_emission=co2
        )
        db.session.add(activity)
        db.session.commit()
        flash('Activity added!')
        return redirect(url_for('dashboard'))
    return render_template('add_activity.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)