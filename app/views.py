import json
from pathlib import Path
from datetime import datetime

from flask import (
    render_template, request, flash,
    redirect, url_for, current_app
)
from .forms import ContactForm


def main():
    return render_template('resume.html', title='Резюме')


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
            log_dir = Path(current_app.instance_path)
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


def home():
    agent = request.user_agent
    return render_template(
        'homepage.html',
        title='Головна сторінка',
        agent=agent
    )


def register_routes(app):
    app.add_url_rule('/', view_func=main)

    app.add_url_rule(
        '/contacts',
        view_func=contacts,
        methods=['GET', 'POST']
    )

    app.add_url_rule(
        '/contact',
        view_func=contacts,
        methods=['GET', 'POST']
    )

    app.add_url_rule('/homepage', view_func=home)