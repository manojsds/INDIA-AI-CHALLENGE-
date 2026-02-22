TAXONOMY = {
    # TEXTILES
    "cotton": "Textiles",
    "silk": "Textiles",
    "saree": "Textiles",
    "fabric": "Textiles",
    "handloom": "Textiles",
    "textile": "Textiles",
    "cloth": "Textiles",
    "yarn": "Textiles",
    
    # SPICES
    "chilli": "Spices",
    "turmeric": "Spices",
    "cumin": "Spices",
    "black pepper": "Spices",
    "pepper": "Spices",
    "coriander": "Spices",
    "cardamom": "Spices",
    "spice": "Spices",
    "ginger": "Spices",
    "garlic": "Spices",
    
    # GRAINS
    "rice": "Grains",
    "wheat": "Grains",
    "pulses": "Grains",
    "dal": "Grains",
    "grain": "Grains",
    "cereal": "Grains",
    "basmati": "Grains",
    
    # VEGETABLES
    "tomato": "Vegetables",
    "onion": "Vegetables",
    "potato": "Vegetables",
    "cucumber": "Vegetables",
    "spinach": "Vegetables",
    "vegetable": "Vegetables",
    "veggie": "Vegetables",
    
    # DAIRY
    "honey": "Agro Products",
    "jaggery": "Agro Products",
    "ghee": "Dairy",
    "milk": "Dairy",
    "cheese": "Dairy",
    "paneer": "Dairy",
    "butter": "Dairy",
    "curd": "Dairy",
    "yogurt": "Dairy",
    
    # HANDICRAFTS
    "handicraft": "Handicrafts",
    "pottery": "Handicrafts",
    "craft": "Handicrafts",
    "wooden": "Handicrafts",
    "jewelry": "Handicrafts",
    "art": "Handicrafts",
    
    # LEATHER
    "leather": "Leather",
    "footwear": "Leather",
    "shoe": "Leather",
    "belt": "Leather",
    
    # ELECTRONICS
    "electronic": "Electronics",
    "pcb": "Electronics",
    "component": "Electronics",
    "circuit": "Electronics",
    
    # FOOD PROCESSING
    "pickle": "Food Processing",
    "chutney": "Food Processing",
    "snack": "Food Processing",
    "packaged": "Food Processing",
    "processed": "Food Processing",
}

def classify_product(product_name: str) -> str:
    """Classify product based on taxonomy"""
    product_lower = product_name.lower().strip()
    
    if product_lower in TAXONOMY:
        return TAXONOMY[product_lower]
    
    # Check for partial matches
    for key, category in TAXONOMY.items():
        if key in product_lower or product_lower in key:
            return category
    
    return "Other"
