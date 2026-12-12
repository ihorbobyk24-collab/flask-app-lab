from pathlib import Path
from contextlib import contextmanager
from datetime import datetime

from flask import current_app
from tinydb import TinyDB


@contextmanager
def products_table(initial_products):
    db_path = Path(current_app.config.get(
        "PRODUCTS_DB_PATH",
        Path(current_app.root_path).parent / "data" / "products.json"
    ))

    db_path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not db_path.exists()

    with TinyDB(db_path, encoding="utf-8", ensure_ascii=False, indent=4) as db:
        table = db.table("products")

        if is_new:
            for product in initial_products:
                table.insert({
                    **product,
                    "category": "Електроніка",
                    "quantity": 0,
                    "image": "",
                    "created_at": datetime.now().isoformat(timespec="seconds")
                })

        yield table