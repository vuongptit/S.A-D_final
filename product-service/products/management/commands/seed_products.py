from decimal import Decimal

from django.core.management.color import no_style
from django.core.management.base import BaseCommand
from django.db import connection, transaction

from products.models import Book, Category, Electronics, Fashion, Product, ProductImage, ProductType


def unsplash_photo(photo_id):
    return f"https://images.unsplash.com/{photo_id}?auto=format&fit=crop&w=900&q=80"


PRODUCT_IMAGES = {
    "Apple iPhone 15 Pro": "https://commons.wikimedia.org/wiki/Special:FilePath/IPhone_15_Pro_Vector.svg?width=900",
    "Samsung Galaxy S24 Ultra": "https://commons.wikimedia.org/wiki/Special:FilePath/Samsung_Galaxy_S24%2C_Sperrbildschirm.JPG?width=900",
    "Google Pixel 8 Pro": unsplash_photo("photo-1598327105666-5b89351aff97"),
    "Xiaomi Redmi Note 13 Pro": unsplash_photo("photo-1511707171634-5f897ff02aa9"),
    "Apple MacBook Air M3": unsplash_photo("photo-1517336714731-489689fd1ca8"),
    "Lenovo ThinkPad X1 Carbon": "https://commons.wikimedia.org/wiki/Special:FilePath/Lenovo_ThinkPad_X1_Ultrabook.jpg?width=900",
    "ASUS ROG Zephyrus G14": unsplash_photo("photo-1603302576837-37561b2e2302"),
    "Sony WH-1000XM5 Headphones": unsplash_photo("photo-1505740420928-5e560c06d30e"),
    "Apple AirPods Pro 2": "https://commons.wikimedia.org/wiki/Special:FilePath/AirPods_Pro_3_with_case.jpg?width=900",
    "Logitech MX Master 3S": unsplash_photo("photo-1527814050087-3793815479db"),
    "Sony PlayStation 5": "https://commons.wikimedia.org/wiki/Special:FilePath/Black_and_white_Playstation_5_base_edition_with_controller.png?width=900",
    "Microsoft Xbox Series X": "https://commons.wikimedia.org/wiki/Special:FilePath/Xbox_Series_X_S_color.svg?width=900",
    "Canon EOS R50 Camera": "https://commons.wikimedia.org/wiki/Special:FilePath/Canon_EOS_R50_%2852694437103%29.jpg?width=900",
    "DJI Mini 4 Pro Drone": unsplash_photo("photo-1473968512647-3e447244af8f"),
    "Anker 737 Power Bank": unsplash_photo("photo-1609091839311-d5365f9ff1c5"),
    "Bose SoundLink Flex": unsplash_photo("photo-1608043152269-423dbba4e7e1"),
    "Apple iPad Air": "https://commons.wikimedia.org/wiki/Special:FilePath/IPad_Air_2020_%2851012790753%29.jpg?width=900",
    "Samsung Galaxy Tab S9": unsplash_photo("photo-1544244015-0df4b3ffc6b0"),
    "Philips Hue Starter Kit": unsplash_photo("photo-1558002038-1055907df827"),
    "Dyson V12 Detect Slim": unsplash_photo("photo-1558317374-067fb5f30001"),
    "Nintendo Switch OLED": unsplash_photo("photo-1578303512597-81e6cc155b3e"),
    "Kindle Paperwhite": unsplash_photo("photo-1544716278-ca5e3f4abd8c"),
    "Garmin Forerunner 265": "https://commons.wikimedia.org/wiki/Special:FilePath/Forerunner_945_Music.jpg?width=900",
    "GoPro HERO12 Black": unsplash_photo("photo-1502920917128-1aa500764cbd"),
    "Dell UltraSharp U2723QE": unsplash_photo("photo-1527443224154-c4a3942d3acf"),
    "TP-Link Deco XE75": unsplash_photo("photo-1606904825846-647eb07f5be2"),
    "Razer BlackWidow V4": unsplash_photo("photo-1587829741301-dc798b83add3"),
    "Elgato Stream Deck MK.2": unsplash_photo("photo-1550745165-9bc0b252726f"),
    "Samsung T7 Shield SSD 1TB": unsplash_photo("photo-1597872200969-2b65d56bd16b"),
    "JBL Flip 6": unsplash_photo("photo-1545454675-3531b543be5d"),
    "Levi's 501 Original Fit Jeans": unsplash_photo("photo-1542272604-787c3835535d"),
    "Nike Air Max 270": unsplash_photo("photo-1542291026-7eec264c27ff"),
    "Adidas Ultraboost Light": unsplash_photo("photo-1549298916-b41d501d3772"),
    "Uniqlo Oxford Slim Shirt": unsplash_photo("photo-1596755094514-f87e34085b2c"),
    "Zara Satin Midi Dress": unsplash_photo("photo-1595777457583-95e059d581b8"),
    "H&M Linen Blazer": unsplash_photo("photo-1592878904946-b3cd8ae243d0"),
    "North Face Nuptse Jacket": unsplash_photo("photo-1543076447-215ad9ba6923"),
    "Patagonia Better Sweater": unsplash_photo("photo-1520975954732-35dd22299614"),
    "Herschel Little America Backpack": unsplash_photo("photo-1553062407-98eeb64c6a62"),
    "Samsonite Freeform Carry-On": unsplash_photo("photo-1565026057447-bc90a3dceb87"),
    "Ray-Ban Wayfarer Sunglasses": unsplash_photo("photo-1511499767150-a48a237f0083"),
    "Casio G-Shock DW5600": unsplash_photo("photo-1524592094714-0f0654e20314"),
    "Coach Tabby Shoulder Bag": unsplash_photo("photo-1590874103328-eac38a683ce7"),
    "New Balance 990v6": unsplash_photo("photo-1460353581641-37baddab0fa2"),
    "Muji Cotton Crew Neck Tee": unsplash_photo("photo-1521572163474-6864f9cf17ab"),
    "Lululemon ABC Jogger": unsplash_photo("photo-1473966968600-fa801b869a1a"),
    "Mango Wool Blend Coat": unsplash_photo("photo-1539533018447-63fcce2678e3"),
    "Converse Chuck Taylor 70": unsplash_photo("photo-1494496195158-c3becb4f2475"),
    "Tommy Hilfiger Polo Shirt": unsplash_photo("photo-1581655353564-df123a1eb820"),
    "Calvin Klein Leather Belt": unsplash_photo("photo-1624222247344-550fb60583dc"),
    "Nike Dri-FIT Training Tee": unsplash_photo("photo-1503341504253-dff4815485f1"),
    "Adidas Essentials Hoodie": unsplash_photo("photo-1556821840-3a63f95609a7"),
    "Uniqlo Ultra Light Down Vest": unsplash_photo("photo-1608063615781-e2ef8c73d114"),
    "Zara Straight Fit Chinos": unsplash_photo("photo-1473966968600-fa801b869a1a"),
    "New Era Yankees Cap": unsplash_photo("photo-1521369909029-2afed882baee"),
    "Vans Old Skool": unsplash_photo("photo-1525966222134-fcfa99b8ae77"),
    "Columbia Watertight II Jacket": unsplash_photo("photo-1489987707025-afc232f7ea0f"),
    "Timberland 6-Inch Premium Boot": unsplash_photo("photo-1520639888713-7851133b1ed0"),
    "Under Armour Tech Shorts": unsplash_photo("photo-1562157873-818bc0726f68"),
    "Fossil Derrick Leather Wallet": unsplash_photo("photo-1627123424574-724758594e93"),
}


def image_url(product_name):
    return PRODUCT_IMAGES[product_name]


ELECTRONICS = [
    ("Apple iPhone 15 Pro", "999.00", 42, "Apple", 12, "premium iOS smartphone with titanium body and pro camera", "iphone smartphone"),
    ("Samsung Galaxy S24 Ultra", "1199.00", 38, "Samsung", 12, "flagship Android smartphone with S Pen and excellent zoom camera", "samsung smartphone"),
    ("Google Pixel 8 Pro", "899.00", 32, "Google", 12, "AI-first Android smartphone with computational photography", "google pixel phone"),
    ("Xiaomi Redmi Note 13 Pro", "329.00", 75, "Xiaomi", 12, "mid-range smartphone with fast charging and high refresh display", "xiaomi smartphone"),
    ("Apple MacBook Air M3", "1099.00", 24, "Apple", 12, "lightweight laptop for students, office work, and creators", "macbook laptop"),
    ("Lenovo ThinkPad X1 Carbon", "1499.00", 18, "Lenovo", 24, "business laptop with durable chassis and excellent keyboard", "thinkpad laptop"),
    ("ASUS ROG Zephyrus G14", "1599.00", 16, "ASUS", 24, "compact gaming laptop with strong GPU performance", "gaming laptop"),
    ("Sony WH-1000XM5 Headphones", "399.00", 54, "Sony", 12, "wireless noise cancelling headphones for travel and office work", "sony headphones"),
    ("Apple AirPods Pro 2", "249.00", 68, "Apple", 12, "wireless earbuds with active noise cancellation and spatial audio", "airpods earbuds"),
    ("Logitech MX Master 3S", "99.00", 80, "Logitech", 12, "ergonomic wireless mouse for productivity workflows", "wireless mouse"),
    ("Sony PlayStation 5", "499.00", 21, "Sony", 12, "4K gaming console with fast SSD and DualSense controller", "playstation console"),
    ("Microsoft Xbox Series X", "499.00", 19, "Microsoft", 12, "high-performance 4K gaming console for Game Pass users", "xbox console"),
    ("Canon EOS R50 Camera", "679.00", 15, "Canon", 12, "mirrorless camera for creators and travel photography", "canon camera"),
    ("DJI Mini 4 Pro Drone", "759.00", 17, "DJI", 12, "compact camera drone with obstacle sensing", "dji drone"),
    ("Anker 737 Power Bank", "159.00", 63, "Anker", 12, "high-capacity USB-C portable charger for phones and laptops", "power bank"),
    ("Bose SoundLink Flex", "149.00", 48, "Bose", 12, "portable waterproof Bluetooth speaker with balanced sound", "bluetooth speaker"),
    ("Apple iPad Air", "599.00", 29, "Apple", 12, "thin tablet for drawing, note taking, and entertainment", "ipad tablet"),
    ("Samsung Galaxy Tab S9", "799.00", 26, "Samsung", 12, "premium Android tablet with AMOLED display", "android tablet"),
    ("Philips Hue Starter Kit", "179.00", 44, "Philips", 12, "smart lighting kit for connected homes", "smart lights"),
    ("Dyson V12 Detect Slim", "649.00", 14, "Dyson", 24, "cordless vacuum cleaner with laser dust detection", "vacuum cleaner"),
    ("Nintendo Switch OLED", "349.00", 35, "Nintendo", 12, "hybrid game console with vivid OLED screen", "nintendo switch console"),
    ("Kindle Paperwhite", "149.99", 57, "Amazon", 12, "waterproof e-reader with adjustable warm light", "kindle ereader"),
    ("Garmin Forerunner 265", "449.99", 28, "Garmin", 12, "GPS running smartwatch with AMOLED display", "garmin running watch"),
    ("GoPro HERO12 Black", "399.99", 31, "GoPro", 12, "rugged action camera with high-resolution video", "gopro action camera"),
    ("Dell UltraSharp U2723QE", "579.99", 22, "Dell", 36, "27-inch 4K productivity monitor with USB-C hub", "dell 4k monitor"),
    ("TP-Link Deco XE75", "299.99", 40, "TP-Link", 24, "mesh Wi-Fi 6E system for whole-home coverage", "mesh wifi router"),
    ("Razer BlackWidow V4", "169.99", 46, "Razer", 12, "mechanical gaming keyboard with tactile switches", "mechanical keyboard"),
    ("Elgato Stream Deck MK.2", "149.99", 33, "Elgato", 12, "customizable controller for streamers and creators", "stream deck controller"),
    ("Samsung T7 Shield SSD 1TB", "109.99", 65, "Samsung", 36, "rugged portable SSD for fast file transfers", "portable ssd"),
    ("JBL Flip 6", "129.95", 59, "JBL", 12, "portable waterproof Bluetooth speaker", "jbl bluetooth speaker"),
]

BOOKS = [
    ("Atomic Habits", "16.20", 120, "James Clear", "Avery", "9780735211292", "practical guide to building good habits and breaking bad ones"),
    ("Clean Code", "37.99", 86, "Robert C. Martin", "Prentice Hall", "9780132350884", "software craftsmanship handbook for writing maintainable code"),
    ("The Pragmatic Programmer", "42.50", 73, "David Thomas and Andrew Hunt", "Addison-Wesley", "9780135957059", "classic guide for pragmatic software engineers"),
    ("Designing Data-Intensive Applications", "55.00", 64, "Martin Kleppmann", "O'Reilly Media", "9781449373320", "distributed systems and data architecture reference"),
    ("Deep Learning with Python", "49.99", 51, "Francois Chollet", "Manning", "9781617296864", "practical deep learning guide with modern neural networks"),
    ("Hands-On Machine Learning", "59.99", 48, "Aurelien Geron", "O'Reilly Media", "9781098125974", "machine learning with scikit-learn and neural networks"),
    ("Python Crash Course", "39.95", 78, "Eric Matthes", "No Starch Press", "9781718502703", "hands-on introduction to Python programming"),
    ("Eloquent JavaScript", "34.99", 70, "Marijn Haverbeke", "No Starch Press", "9781593279509", "modern JavaScript programming book"),
    ("System Design Interview", "36.00", 67, "Alex Xu", "ByteByteGo", "9781736049112", "system design interview preparation guide"),
    ("Refactoring", "47.99", 43, "Martin Fowler", "Addison-Wesley", "9780134757599", "improving existing code through disciplined refactoring"),
    ("The Lean Startup", "18.99", 92, "Eric Ries", "Crown Currency", "9780307887894", "startup product development and validated learning"),
    ("Hooked", "15.99", 88, "Nir Eyal", "Portfolio", "9781591847786", "product habit formation and user engagement"),
    ("Inspired", "29.99", 61, "Marty Cagan", "Wiley", "9781119387503", "technology product management playbook"),
    ("Measure What Matters", "19.99", 76, "John Doerr", "Portfolio", "9780525536222", "OKR goal-setting framework for teams"),
    ("Thinking, Fast and Slow", "18.49", 81, "Daniel Kahneman", "Farrar Straus Giroux", "9780374533557", "behavioral economics and human decision making"),
    ("The Psychology of Money", "17.99", 104, "Morgan Housel", "Harriman House", "9780857197689", "timeless lessons on wealth and behavior"),
    ("Good Strategy Bad Strategy", "21.99", 58, "Richard Rumelt", "Crown Currency", "9780307886231", "clear framework for business strategy"),
    ("Blue Ocean Strategy", "22.50", 46, "W. Chan Kim and Renee Mauborgne", "Harvard Business Review Press", "9781625274496", "creating uncontested market space"),
    ("Sprint", "24.99", 52, "Jake Knapp", "Simon & Schuster", "9781501121746", "five-day process for solving product problems"),
    ("Don't Make Me Think", "31.99", 69, "Steve Krug", "New Riders", "9780321965516", "practical web usability principles"),
    ("The Mom Test", "24.99", 44, "Rob Fitzpatrick", "CreateSpace", "9781492180746", "customer discovery guide for product builders"),
    ("Continuous Discovery Habits", "29.99", 37, "Teresa Torres", "Product Talk", "9781736633304", "product discovery habits for teams"),
    ("Team Topologies", "39.99", 40, "Matthew Skelton and Manuel Pais", "IT Revolution Press", "9781942788812", "organizing software teams for fast flow"),
    ("Accelerate", "27.99", 55, "Nicole Forsgren, Jez Humble, and Gene Kim", "IT Revolution Press", "9781942788331", "software delivery performance research"),
    ("The Phoenix Project", "19.99", 62, "Gene Kim, Kevin Behr, and George Spafford", "IT Revolution Press", "9780988262591", "DevOps business novel"),
    ("Domain-Driven Design", "54.99", 34, "Eric Evans", "Addison-Wesley", "9780321125217", "strategic design for complex software domains"),
    ("Building Microservices", "49.99", 42, "Sam Newman", "O'Reilly Media", "9781492034025", "designing fine-grained distributed systems"),
    ("Site Reliability Engineering", "44.99", 50, "Betsy Beyer, Chris Jones, Jennifer Petoff, and Niall Murphy", "O'Reilly Media", "9781491929124", "Google's approach to reliable systems"),
    ("Make Time", "18.00", 71, "Jake Knapp and John Zeratsky", "Currency", "9780525572428", "practical guide to focus and daily energy"),
    ("The Design of Everyday Things", "18.99", 68, "Don Norman", "Basic Books", "9780465050659", "human-centered design principles"),
]

FASHION = [
    ("Levi's 501 Original Fit Jeans", "79.50", 90, "32x32", "Raw Denim", "classic straight-leg denim jeans with button fly", "denim jeans"),
    ("Nike Air Max 270", "150.00", 66, "10", "Black/White", "lifestyle sneakers with visible air cushioning", "nike sneakers"),
    ("Adidas Ultraboost Light", "190.00", 58, "10", "Core Black", "running shoes with responsive cushioning", "adidas running shoes"),
    ("Uniqlo Oxford Slim Shirt", "39.90", 130, "M", "White", "cotton office shirt for smart casual outfits", "white oxford shirt"),
    ("Zara Satin Midi Dress", "79.90", 45, "M", "Emerald", "elegant midi dress for evening occasions", "satin dress"),
    ("H&M Linen Blazer", "69.99", 60, "M", "Beige", "lightweight linen blazer for warm weather", "linen blazer"),
    ("North Face Nuptse Jacket", "320.00", 34, "L", "Black", "warm insulated jacket for winter travel", "puffer jacket"),
    ("Patagonia Better Sweater", "139.00", 42, "L", "Navy", "fleece jacket for outdoor layering", "fleece jacket"),
    ("Herschel Little America Backpack", "120.00", 72, "One Size", "Raven", "backpack with laptop sleeve for daily carry", "backpack"),
    ("Samsonite Freeform Carry-On", "199.00", 39, "Carry-On", "Navy", "lightweight suitcase for short business trips", "suitcase"),
    ("Ray-Ban Wayfarer Sunglasses", "171.00", 54, "One Size", "Black", "classic sunglasses with durable acetate frame", "sunglasses"),
    ("Casio G-Shock DW5600", "74.95", 83, "One Size", "Black", "durable digital watch with shock resistance", "digital watch"),
    ("Coach Tabby Shoulder Bag", "395.00", 22, "One Size", "Chalk", "structured leather shoulder bag", "shoulder bag"),
    ("New Balance 990v6", "199.99", 47, "10", "Grey", "premium lifestyle sneakers with supportive cushioning", "new balance sneakers"),
    ("Muji Cotton Crew Neck Tee", "14.90", 160, "M", "White", "minimal everyday cotton t-shirt", "cotton tshirt"),
    ("Lululemon ABC Jogger", "128.00", 57, "M", "Obsidian", "comfortable jogger pants for travel and commuting", "jogger pants"),
    ("Mango Wool Blend Coat", "249.99", 29, "M", "Camel", "tailored wool blend coat for cold weather", "wool coat"),
    ("Converse Chuck Taylor 70", "90.00", 74, "10", "Black", "canvas high-top sneakers with vintage styling", "converse sneakers"),
    ("Tommy Hilfiger Polo Shirt", "59.50", 95, "M", "Navy", "classic cotton polo shirt", "polo shirt"),
    ("Calvin Klein Leather Belt", "49.00", 110, "M", "Brown", "minimal leather belt for daily wear", "leather belt"),
    ("Nike Dri-FIT Training Tee", "35.00", 105, "M", "Black", "lightweight moisture-wicking training shirt", "training tee"),
    ("Adidas Essentials Hoodie", "60.00", 88, "M", "Grey", "soft fleece hoodie for everyday wear", "adidas hoodie"),
    ("Uniqlo Ultra Light Down Vest", "49.90", 77, "M", "Navy", "packable insulated vest for layering", "down vest"),
    ("Zara Straight Fit Chinos", "59.90", 69, "32", "Khaki", "versatile cotton chinos for smart casual outfits", "khaki chinos"),
    ("New Era Yankees Cap", "39.99", 93, "One Size", "Navy", "classic adjustable baseball cap", "baseball cap"),
    ("Vans Old Skool", "75.00", 64, "10", "Black/White", "canvas and suede skate shoes", "vans skate shoes"),
    ("Columbia Watertight II Jacket", "74.99", 52, "L", "Graphite", "lightweight waterproof rain jacket", "rain jacket"),
    ("Timberland 6-Inch Premium Boot", "198.00", 38, "10", "Wheat", "durable leather work boot", "timberland boot"),
    ("Under Armour Tech Shorts", "30.00", 118, "M", "Black", "quick-dry athletic shorts", "athletic shorts"),
    ("Fossil Derrick Leather Wallet", "54.00", 84, "One Size", "Brown", "bifold leather wallet with multiple card slots", "leather wallet"),
]


class Command(BaseCommand):
    help = "Seed product-service with a production-like catalog limited to electronics, book, and fashion."

    def add_arguments(self, parser):
        parser.add_argument("--reset", action="store_true", help="Remove existing products/categories before seeding.")

    @transaction.atomic
    def handle(self, *args, **options):
        if options["reset"]:
            Product.objects.all().delete()
            Category.objects.all().delete()
            self._reset_sequences()

        categories = {
            "electronics": Category.objects.update_or_create(name="electronics", defaults={"is_active": True})[0],
            "book": Category.objects.update_or_create(name="book", defaults={"is_active": True})[0],
            "fashion": Category.objects.update_or_create(name="fashion", defaults={"is_active": True})[0],
        }

        created = updated = 0
        for item in self._items(categories):
            product, was_created = Product.objects.update_or_create(
                name=item["name"],
                defaults={
                    "price": Decimal(item["price"]),
                    "stock": item["stock"],
                    "category": item["category"],
                    "product_type": item["product_type"],
                    "description": item["description"],
                    "is_active": True,
                },
            )
            self._upsert_detail(product, item["detail"])
            self._replace_images(product, item["image_url"])
            created += int(was_created)
            updated += int(not was_created)

        self.stdout.write(self.style.SUCCESS(f"Seeded products: {created} created, {updated} updated."))

    def _reset_sequences(self):
        sequence_sql = connection.ops.sequence_reset_sql(
            no_style(),
            [Category, Product, ProductImage, Book, Electronics, Fashion],
        )
        with connection.cursor() as cursor:
            for sql in sequence_sql:
                cursor.execute(sql)

    def _items(self, categories):
        for name, price, stock, brand, warranty, desc, query in ELECTRONICS:
            yield {
                "category": categories["electronics"],
                "name": name,
                "price": price,
                "stock": stock,
                "product_type": ProductType.ELECTRONICS,
                "description": desc,
                "detail": {"brand": brand, "warranty": warranty},
                "image_url": image_url(name),
            }
        for name, price, stock, author, publisher, isbn, desc in BOOKS:
            yield {
                "category": categories["book"],
                "name": name,
                "price": price,
                "stock": stock,
                "product_type": ProductType.BOOK,
                "description": desc,
                "detail": {"author": author, "publisher": publisher, "isbn": isbn},
                "image_url": f"https://covers.openlibrary.org/b/isbn/{isbn}-L.jpg",
            }
        for name, price, stock, size, color, desc, query in FASHION:
            yield {
                "category": categories["fashion"],
                "name": name,
                "price": price,
                "stock": stock,
                "product_type": ProductType.FASHION,
                "description": desc,
                "detail": {"size": size, "color": color},
                "image_url": image_url(name),
            }

    def _upsert_detail(self, product, detail):
        if product.product_type == ProductType.BOOK:
            Book.objects.update_or_create(product=product, defaults=detail)
        elif product.product_type == ProductType.ELECTRONICS:
            Electronics.objects.update_or_create(product=product, defaults=detail)
        elif product.product_type == ProductType.FASHION:
            Fashion.objects.update_or_create(product=product, defaults=detail)

    def _replace_images(self, product, image):
        ProductImage.objects.filter(product=product).delete()
        ProductImage.objects.create(
            product=product,
            image_url=image,
            alt_text=product.name,
            is_primary=True,
            sort_order=0,
        )
