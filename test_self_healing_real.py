
from core.project_manager import ProjectManager
from core.file_manager import FileManager
from core.quality_agent import QualityAgent
from core.self_healing_agent import SelfHealingAgent


FILES = {
    "catalog.py": '''
def get_product(product_id):
    products = {
        "p1": {
            "name": "Laptop",
            "price": 0,
            "stock": 10
        }
    }
    return products.get(product_id)
''',

    "inventory.py": '''
from catalog import get_product


def reserve_stock(product_id, quantity):
    product = get_product(product_id)

    if product is None:
        return False

    if quantity > product["stock"]:
        return True

    return False
''',

    "pricing.py": '''
def calculate_total(price, quantity, discount=0):
    subtotal = price * quantity
    return subtotal - discount
''',

    "orders.py": '''
from catalog import get_product
from inventory import reserve_stock
from pricing import calculate_total


def create_order(product_id, quantity, discount=0):
    product = get_product(product_id)

    if product is None:
        return {"success": False, "total": 0}

    if not reserve_stock(product_id, quantity):
        return {"success": False, "total": 0}

    total = calculate_total(
        product["price"],
        quantity,
        discount
    )

    return {
        "success": False,
        "total": total,
        "product": product["name"]
    }
''',

    "test_catalog.py": '''
import unittest
from catalog import get_product


class CatalogTests(unittest.TestCase):

    def test_product_price(self):
        product = get_product("p1")
        self.assertEqual(product["price"], 100)

    def test_product_stock(self):
        product = get_product("p1")
        self.assertEqual(product["stock"], 10)


if __name__ == "__main__":
    unittest.main()
''',

    "test_inventory.py": '''
import unittest
from inventory import reserve_stock


class InventoryTests(unittest.TestCase):

    def test_available_stock(self):
        self.assertTrue(reserve_stock("p1", 2))

    def test_insufficient_stock(self):
        self.assertFalse(reserve_stock("p1", 20))

    def test_unknown_product(self):
        self.assertFalse(reserve_stock("unknown", 2))


if __name__ == "__main__":
    unittest.main()
''',

    "test_pricing.py": '''
import unittest
from pricing import calculate_total


class PricingTests(unittest.TestCase):

    def test_without_discount(self):
        self.assertEqual(calculate_total(100, 2), 200)

    def test_percentage_discount(self):
        self.assertEqual(calculate_total(100, 2, 10), 180)


if __name__ == "__main__":
    unittest.main()
''',

    "test_orders.py": '''
import unittest
from orders import create_order


class OrderTests(unittest.TestCase):

    def test_successful_order(self):
        order = create_order("p1", 2, 10)

        self.assertTrue(order["success"])
        self.assertEqual(order["total"], 180)
        self.assertEqual(order["product"], "Laptop")

    def test_unknown_product(self):
        order = create_order("unknown", 2)

        self.assertFalse(order["success"])


if __name__ == "__main__":
    unittest.main()
'''
}


def main():
    print("JUTT AI - ZORLU SELF-HEALING TESTİ")
    print("=" * 55)

    project_manager = ProjectManager()
    file_manager = FileManager(project_manager)

    project = project_manager.create_project(
        name="Self Healing Multi File Test",
        description="Dört dosyalı hatalı sipariş sistemi"
    )

    project_id = project["id"]

    print("Proje oluşturuldu:", project["name"])

    for path, content in FILES.items():
        file_manager.create_file(
            project_id,
            path,
            content
        )

    print("Oluşturulan dosya sayısı:", len(FILES))
    print("Dört kaynak dosyasına kasıtlı hatalar yerleştirildi.")

    quality_agent = QualityAgent(file_manager)

    healing_agent = SelfHealingAgent(
        file_manager,
        quality_agent=quality_agent,
        max_attempts=8
    )

    print("\nİlk test çalıştırılıyor...")

    initial_result = quality_agent.run_tests(
        project_id,
        approved=True
    )

    print("Başlangıç test sonucu:", initial_result["success"])
    print("Başlangıç test sayısı:", initial_result["tests_run"])

    print("\nSELF-HEALING BAŞLATILIYOR...")
    print("=" * 55)

    report = healing_agent.run_and_repair(
        project_id=project_id,
        quality_agent=quality_agent,
        approved=True
    )

    print("\nSON SELF-HEALING RAPORU")
    print("=" * 55)
    print("Başarı:", report.get("success"))
    print("Mesaj:", report.get("message"))
    print("Deneme:", report.get("attempts"))

    print("\nSON DOSYALAR")
    print("=" * 55)

    for path in FILES:
        if not path.startswith("test_"):
            print("\n---", path, "---")
            print(file_manager.read_file(project_id, path))

    print("\nSON TESTLER TEKRAR ÇALIŞTIRILIYOR...")

    final_result = quality_agent.run_tests(
        project_id,
        approved=True
    )

    print("\nNİHAİ TEST SONUCU")
    print("=" * 55)
    print("Başarı:", final_result["success"])
    print("Test sayısı:", final_result["tests_run"])
    print("Mesaj:", final_result["message"])

    print("\nPROJE KLASÖRÜ:")
    print(project_manager.get_project(project_id)["path"])


if __name__ == "__main__":
    main()
