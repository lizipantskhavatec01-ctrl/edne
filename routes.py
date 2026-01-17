import os
from flask import render_template, redirect, url_for, request, flash
from flask_login import login_user, logout_user, login_required, current_user
from ext import app, db
from models import User, Subject
from werkzeug.utils import secure_filename


@app.route('/')
@app.route('/home')
def home():
    subjects = Subject.query.all()
    return render_template('index.html', subjects=subjects)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('ეს იმეილი უკვე დაკავებულია!', 'danger')
            return redirect(url_for('register'))

        new_user = User(username=username, email=email, password=password)
        db.session.add(new_user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and user.password == password:
            login_user(user)
            return redirect(url_for('home'))
        flash('არასწორი სახელი ან პაროლი!', 'danger')
    return render_template('login.html')


@app.route('/add_subject', methods=['GET', 'POST'])
@login_required
def add_subject():
    if request.method == 'POST':
        title = request.form.get('title')
        file = request.files.get('image')
        if file:
            filename = file.filename
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            new_subject = Subject(title=title, image_file=filename, user_id=current_user.id)
            db.session.add(new_subject)
            db.session.commit()
            return redirect(url_for('profile'))
    return render_template('add_subject.html')




@app.route('/profile')
@login_required
def profile():
    user_subjects = Subject.query.filter_by(user_id=current_user.id).all()
    return render_template('profile.html', subjects=user_subjects)

@app.route('/admin')
@login_required
def admin():
    if not current_user.is_admin:
        return redirect(url_for('home'))
    users = User.query.all()
    subjects = Subject.query.all()
    return render_template('admin.html', users=users, subjects=subjects)


@app.route('/delete_subject/<int:subject_id>')
@login_required
def delete_subject(subject_id):
    if not current_user.is_admin:
        return redirect(url_for('home'))
    subject = Subject.query.get_or_404(subject_id)
    db.session.delete(subject)
    db.session.commit()
    return redirect(url_for('admin'))


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('home'))


@app.route('/about')
def about():
    return render_template('about.html')