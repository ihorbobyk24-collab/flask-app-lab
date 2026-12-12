from flask_wtf import FlaskForm
from wtforms import StringField, SelectField, TextAreaField, SubmitField
from wtforms.validators import DataRequired, Length, Email, Regexp


class ContactForm(FlaskForm):
    name = StringField(
        "Ім'я",
        validators=[
            DataRequired(message="Введіть ім'я"),
            Length(min=4, max=10, message="Ім'я має містити від 4 до 10 символів")
        ]
    )

    email = StringField(
        "Електронна пошта",
        validators=[
            DataRequired(message="Введіть електронну пошту"),
            Email(message="Некоректна електронна пошта")
        ]
    )

    phone = StringField(
        "Номер телефону",
        validators=[
            DataRequired(message="Введіть номер телефону"),
            Regexp(r"^\+380[0-9]{9}$", message="Формат телефону: +380XXXXXXXXX")
        ]
    )

    subject = SelectField(
        "Тема звернення",
        choices=[
            ("", "Оберіть тему"),
            ("question", "Загальне питання"),
            ("cooperation", "Співпраця"),
            ("feedback", "Відгук"),
            ("other", "Інше")
        ],
        validators=[
            DataRequired(message="Оберіть тему звернення")
        ]
    )

    message = TextAreaField(
        "Повідомлення",
        validators=[
            DataRequired(message="Введіть повідомлення"),
            Length(max=500, message="Максимальна довжина — 500 символів")
        ]
    )

    submit = SubmitField("Надіслати")