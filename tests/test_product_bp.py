import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from app import create_app
app = create_app('testing')


class ProductBlueprintTest(unittest.TestCase):

    def setUp(self):
        temp_dir = TemporaryDirectory()
        self.addCleanup(temp_dir.cleanup)

        config_patch = patch.dict(app.config, {
            "TESTING": True,
            "WTF_CSRF_ENABLED": False,
            "PRODUCTS_DB_PATH": str(
                Path(temp_dir.name) / "products.json"
            )
        })

        config_patch.start()
        self.addCleanup(config_patch.stop)

        self.client = app.test_client()

        self.product_data = {
            "name": "Test Product",
            "content": "Test description",
            "price": "99.99",
            "category": "Електроніка",
            "quantity": "5"
        }

    def test_product_list(self):
        response = self.client.get("/product")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Laptop", response.data)

    def test_product_detail(self):
        response = self.client.get("/product/1")

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Laptop", response.data)

    def test_product_not_found(self):
        response = self.client.get("/product/9999")

        self.assertEqual(response.status_code, 404)

    def test_product_create(self):
        response = self.client.post(
            "/product/add",
            data=self.product_data,
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Test Product", response.data)

        response = self.client.get("/product/4")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Test Product", response.data)

    def test_product_update(self):
        updated_data = {
            **self.product_data,
            "name": "Updated Laptop",
            "price": "150.50",
            "quantity": "10"
        }

        response = self.client.post(
            "/product/1/edit",
            data=updated_data,
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Updated Laptop", response.data)
        self.assertIn(b"150.50", response.data)

    def test_product_delete(self):
        response = self.client.post(
            "/product/1/delete",
            follow_redirects=True
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get("/product/1")
        self.assertEqual(response.status_code, 404)

    def test_invalid_product(self):
        invalid_data = {
            **self.product_data,
            "name": "TV",
            "price": "-100",
            "quantity": "-5"
        }

        response = self.client.post(
            "/product/add",
            data=invalid_data
        )

        self.assertEqual(response.status_code, 200)

        response = self.client.get("/product/4")
        self.assertEqual(response.status_code, 404)

    def test_delete_get_not_allowed(self):
        response = self.client.get("/product/1/delete")

        self.assertEqual(response.status_code, 405)


if __name__ == "__main__":
    unittest.main()