from flask import render_template, abort
from . import product_bp
from tinydb import Query
from .database import products_table
from pathlib import Path
from datetime import datetime
from uuid import uuid4
from flask import flash, redirect, url_for, request
from .forms import ProductForm, DeleteProductForm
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
       "name": "Gaming PC",
        "price": 1800,
        "content": "Настільний комп’ютер для ігор або роботи з графікою: RTX 4070, 32 ГБ RAM, 1 ТБ SSD."
    }
]


@product_bp.route('', strict_slashes=False)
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
        product=product,
        delete_form=DeleteProductForm()
    )
def save_product_image(image):
    upload_dir = Path(__file__).parent / "static" / "uploads"
    upload_dir.mkdir(parents=True, exist_ok=True)

    extension = Path(image.filename).suffix.lower()
    filename = f"{uuid4().hex}{extension}"

    image.save(upload_dir / filename)

    return f"uploads/{filename}"


@product_bp.route('/add', methods=['GET', 'POST'])
def product_add():
    form = ProductForm()

    if form.validate_on_submit():
        try:
            image_path = ""

            if form.image.data:
                image_path = save_product_image(form.image.data)

            with products_table(products) as table:
                product_id = max(
                    (item["id"] for item in table.all()),
                    default=0
                ) + 1

                table.insert({
                    "id": product_id,
                    "name": form.name.data,
                    "content": form.content.data,
                    "price": float(form.price.data),
                    "category": form.category.data,
                    "quantity": form.quantity.data,
                    "image": image_path,
                    "created_at": datetime.now().isoformat(
                        timespec="seconds"
                    )
                })

            flash("Товар успішно додано!", "success")

        except OSError:
            flash("Помилка під час збереження товару.", "danger")

        return redirect(url_for('.product_list'))

    if request.method == "POST":
        flash("Перевірте правильність заповнення форми.", "danger")

    return render_template(
        'products/product_form.html',
        title='Додавання товару',
        form=form
    )
@product_bp.route('/<int:product_id>/edit', methods=['GET', 'POST'])
def product_edit(product_id):
    with products_table(products) as table:
        product = table.get(Query().id == product_id)

    if product is None:
        abort(404)

    form = ProductForm(data={
        "name": product["name"],
        "content": product["content"],
        "price": product["price"],
        "category": product["category"],
        "quantity": product["quantity"]
    })

    if form.validate_on_submit():
        try:
            image_path = product["image"]

            if form.image.data:
                image_path = save_product_image(form.image.data)

            with products_table(products) as table:
                table.update({
                    "name": form.name.data,
                    "content": form.content.data,
                    "price": float(form.price.data),
                    "category": form.category.data,
                    "quantity": form.quantity.data,
                    "image": image_path
                }, Query().id == product_id)

            flash("Товар успішно оновлено!", "success")

        except OSError:
            flash("Помилка під час оновлення товару.", "danger")

        return redirect(url_for(
            '.product_detail',
            product_id=product_id
        ))

    if request.method == "POST":
        flash("Перевірте правильність заповнення форми.", "danger")

    return render_template(
        'products/product_form.html',
        title='Редагування товару',
        form=form,
        product=product
    )
@product_bp.route('/<int:product_id>/delete', methods=['POST'])
def product_delete(product_id):
    form = DeleteProductForm()

    if not form.validate_on_submit():
        abort(400)

    with products_table(products) as table:
        product = table.get(Query().id == product_id)

        if product is None:
            abort(404)

        table.remove(Query().id == product_id)

    flash("Товар успішно видалено!", "success")

    return redirect(url_for('.product_list'))