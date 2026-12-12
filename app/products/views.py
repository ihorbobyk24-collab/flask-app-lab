from flask import render_template, abort
from . import product_bp
from tinydb import Query
from .database import products_table

products = [
    {
        "id": 1,
        "name": "Laptop",
        "price": 1200,
        "content": "Потужний ноутбук з процесором Intel Core i7, 16 ГБ оперативної пам’яті та SSD на 512 ГБ."
    },
    {
        "id": 2,
        "name": "Phone",
        "price": 800,
        "content": "Смартфон із 6.5-дюймовим OLED-дисплеєм, подвійною камерою та акумулятором на 5000 мА·год."
    },
    {
        "id": 3,
        "name": "PC",
        "price": 1800,
        "content": "Настільний комп’ютер для ігор або роботи з графікою: RTX 4070, 32 ГБ RAM, 1 ТБ SSD."
    }
]


@product_bp.route('/')
def product_list():
    with products_table(products) as table:
        items = table.all()

    return render_template(
        'products/products.html',
        title='Товари',
        products=items
    )


@product_bp.route('/<int:product_id>')
def product_detail(product_id):
    with products_table(products) as table:
        product = table.get(Query().id == product_id)

    if product is None:
        abort(404)

    return render_template(
        'products/detail_product.html',
        title=product['name'],
        product=product
    )