
from core.project_manager import ProjectManager
from core.file_manager import FileManager
from core.quality_agent import QualityAgent
from core.failure_analysis_agent import FailureAnalysisAgent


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
        self.assertEqual(get_product("p1")["price"], 100)

if __name__ == "__main__":
    unittest.main()
''',

    "test_inventory.py": '''
import unittest
from inventory import reserve_stock

class InventoryTests(unittest.TestCase):
    def test_available_stock(self):
        self.assertTrue(reserve_stock("p1", 2))

if __name__ == "__main__":
    unittest.main()
''',

    "test_pricing.py": '''
import unittest
from pricing import calculate_total

class PricingTests(unittest.TestCase):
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

if __name__ == "__main__":
    unittest.main()
'''
}


def main():
    print("JUTT AI - FAILURE ANALYSIS TESTİ")
    print("=" * 50)

    project_manager = ProjectManager()
    file_manager = FileManager(project_manager)

    project = project_manager.create_project(
        name="Failure Analysis Test",
        description="Çok dosyalı hata teşhis testi"
    )

    project_id = project["id"]

    for path, content in FILES.items():
        file_manager.create_file(
            project_id,
            path,
            content
        )

    print("Proje oluşturuldu:", project_id)

    quality_agent = QualityAgent(file_manager)

    print("\nTestler çalıştırılıyor...")

    test_result = quality_agent.run_tests(
        project_id,
        approved=True
    )

    print("Test başarılı:", test_result["success"])
    print("Test sayısı:", test_result["tests_run"])

    analyzer = FailureAnalysisAgent(file_manager)

    report = analyzer.analyze(
        project_id,
        test_result
    )

    analyzer.print_report(report)

    print("\nBEKLENEN ADAY DOSYALAR")
    print("- catalog.py")
    print("- inventory.py")
    print("- pricing.py")
    print("- orders.py")

    print("\nGERÇEK ADAY DOSYALAR")
    for path in report["candidate_files"]:
        print("-", path)

    print("\nProje klasörü:")
    print(project_manager.get_project(project_id)["path"])


if __name__ == "__main__":
    main()
