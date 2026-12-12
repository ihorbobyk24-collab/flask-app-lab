import json
from pathlib import Path
from datetime import datetime

from flask import render_template, request, flash, redirect, url_for
from . import app
from .forms import ContactForm


@app.route('/')
def main():
    return render_template('resume.html', title='Резюме')


@app.route('/contact', methods=['GET', 'POST'])
@app.route('/contacts', methods=['GET', 'POST'])
def contacts():
    form = ContactForm()

    if form.validate_on_submit():
        data = {
            'name': form.name.data,
            'email': form.email.data,
            'phone': form.phone.data,
            'subject': form.subject.data,
            'message': form.message.data,
            'created_at': datetime.now().isoformat()
        }

        try:
            log_dir = Path(app.instance_path)
            log_dir.mkdir(parents=True, exist_ok=True)

            with open(log_dir / 'contacts.log', 'a', encoding='utf-8') as file:
                file.write(json.dumps(data, ensure_ascii=False) + '\n')

            flash('Повідомлення успішно надіслано!', 'success')

        except OSError:
            flash('Помилка під час збереження повідомлення.', 'danger')

        return redirect(url_for('contacts'))

    if request.method == 'POST':
        flash('Перевірте правильність заповнення форми.', 'danger')

    return render_template(
        'contacts.html',
        title='Контакти',
        form=form
    )


@app.route('/homepage')
def home():
    agent = request.user_agent
    return render_template(
        'homepage.html',
        title='Головна сторінка',
        agent=agent
    )