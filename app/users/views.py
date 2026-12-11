
import re
from flask import (
    render_template, request, redirect,
    url_for, session, flash, current_app
)
from . import user_bp


@user_bp.route('/hi/<string:name>')
def greetings(name):
    name = name.upper()
    age = request.args.get('age', None, type=int)

    return render_template(
        'users/hi.html',
        title='Користувачі',
        name=name,
        age=age
    )


@user_bp.route('/admin')
def admin():
    return redirect(
        url_for('users.greetings', name='administrator', age=45)
    )


@user_bp.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if username == 'user1' and password == '1234':
            session['username'] = username
            flash('Ви успішно увійшли в систему!', 'success')
            return redirect(url_for('users.profile'))

        flash("Неправильне ім'я користувача або пароль!", 'danger')
        return redirect(url_for('users.login'))

    return render_template(
        'users/login.html',
        title='Вхід'
    )


def get_user_cookies():
    session_cookie = current_app.config['SESSION_COOKIE_NAME']

    return {
        key: value
        for key, value in request.cookies.items()
        if key not in [session_cookie, 'profile_theme']
    }

@user_bp.route('/profile')
def profile():
    if 'username' not in session:
        flash('Спочатку увійдіть у систему!', 'danger')
        return redirect(url_for('users.login'))

    theme = 'dark' if request.cookies.get('profile_theme') == 'dark' else 'light'

    return render_template(
        'users/profile.html',
        title='Профіль',
        username=session['username'],
        cookies=get_user_cookies(),
        theme=theme
    )


@user_bp.route('/logout', methods=['POST'])
def logout():
    session.pop('username', None)
    flash('Ви успішно вийшли із системи!', 'info')
    return redirect(url_for('users.login'))


@user_bp.route('/add-cookie', methods=['POST'])
def add_cookie():
    if 'username' not in session:
        flash('Спочатку увійдіть у систему!', 'danger')
        return redirect(url_for('users.login'))

    key = request.form.get('key', '').strip()
    value = request.form.get('value', '')
    max_age = request.form.get('max_age', type=int)

    if (not re.fullmatch(r'[a-zA-Z0-9_-]{1,64}', key)
            or key in [current_app.config['SESSION_COOKIE_NAME'], 'profile_theme']
            or not value
            or len(value.encode('utf-8')) > 500
            or max_age is None
            or max_age <= 0):
        flash('Введіть коректні дані кукі!', 'danger')
        return redirect(url_for('users.profile'))

    response = redirect(url_for('users.profile'))
    response.set_cookie(key, value, max_age=max_age)

    flash(f'Кукі "{key}" успішно додано!', 'success')

    return response


@user_bp.route('/delete-cookie', methods=['POST'])
def delete_cookie():
    if 'username' not in session:
        flash('Спочатку увійдіть у систему!', 'danger')
        return redirect(url_for('users.login'))

    key = request.form.get('key', '').strip()
    response = redirect(url_for('users.profile'))

    if key in get_user_cookies():
        response.delete_cookie(key)
        flash(f'Кукі "{key}" успішно видалено!', 'success')
    else:
        flash('Кукі з таким ключем не знайдено!', 'warning')

    return response


@user_bp.route('/delete-all-cookies', methods=['POST'])
def delete_all_cookies():
    if 'username' not in session:
        flash('Спочатку увійдіть у систему!', 'danger')
        return redirect(url_for('users.login'))

    response = redirect(url_for('users.profile'))

    for key in get_user_cookies():
        response.delete_cookie(key)

    flash('Усі користувацькі кукі успішно видалено!', 'success')

    return response

@user_bp.route('/set-theme/<theme>', methods=['POST'])
def set_theme(theme):
    if 'username' not in session:
        flash('Спочатку увійдіть у систему!', 'danger')
        return redirect(url_for('users.login'))

    if theme not in ['light', 'dark']:
        flash('Невідома кольорова схема!', 'danger')
        return redirect(url_for('users.profile'))

    response = redirect(url_for('users.profile'))
    response.set_cookie('profile_theme', theme, max_age=31536000)

    flash('Кольорову схему успішно змінено!', 'success')

    return response