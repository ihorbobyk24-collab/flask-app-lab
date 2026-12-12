from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileSize

from wtforms import (
    StringField,
    TextAreaField,
    DecimalField,
    SelectField,
    IntegerField,
    SubmitField
)

from wtforms.validators import (
    DataRequired,
    InputRequired,
    Length,
    NumberRange,
    ValidationError
)


class ProductForm(FlaskForm):
    name = StringField(
        "Назва товару",
        validators=[
            DataRequired(message="Введіть назву товару"),
            Length(min=3, message="Назва має містити мінімум 3 символи")
        ]
    )

    content = TextAreaField(
        "Опис товару",
        validators=[
            DataRequired(message="Введіть опис товару")
        ],
        render_kw={"rows": 5, "cols": 40}
    )

    price = DecimalField(
        "Ціна ($)",
        places=2,
        validators=[
            InputRequired(message="Введіть ціну товару")
        ],
        render_kw={"step": "0.01", "min": "0.01"}
    )

    category = SelectField(
        "Категорія",
        choices=[
            ("", "Оберіть категорію"),
            ("Електроніка", "Електроніка"),
            ("Комп'ютери", "Комп'ютери"),
            ("Аксесуари", "Аксесуари"),
            ("Побутова техніка", "Побутова техніка"),
            ("Інше", "Інше")
        ],
        validators=[
            DataRequired(message="Оберіть категорію")
        ]
    )

    quantity = IntegerField(
        "Кількість",
        validators=[
            InputRequired(message="Введіть кількість товару"),
            NumberRange(min=0, message="Кількість не може бути від'ємною")
        ]
    )

    image = FileField(
        "Зображення товару",
        validators=[
            FileAllowed(
                ["png", "jpg", "jpeg"],
                message="Дозволені лише PNG, JPG та JPEG"
            ),
            FileSize(
                max_size=5 * 1024 * 1024,
                message="Розмір зображення не може перевищувати 5 МБ"
            )
        ]
    )

    submit = SubmitField("Зберегти товар")

    def validate_price(self, field):
        if field.data is None:
            return

        if not field.data.is_finite() or field.data <= 0:
            raise ValidationError("Ціна має бути більшою за 0")

        if field.data.as_tuple().exponent < -2:
            raise ValidationError("Допускається максимум 2 знаки після коми")
class DeleteProductForm(FlaskForm):
    submit = SubmitField("Видалити")