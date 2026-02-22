from typing import List, Tuple, Optional

def calculate_match_score(
    market: dict,
    quantity: Optional[float],
    location: Optional[str],
    category: str,
    weights: dict = None
) -> Tuple[float, str, dict]:
    """Calculate enhanced match score for SNP mapping with TEAM initiative criteria
    
    Args:
        market: SNP market details
        quantity: Production volume
        location: MSME location
        category: Product category
        weights: Configurable weights dict (location_weight, category_weight, etc.)
    """
    
    # Default weights if not provided (backward compatibility)
    if weights is None:
        weights = {
            "location_weight": 25.0,
            "category_weight": 25.0,
            "volume_weight": 25.0,
            "capacity_weight": 15.0,
            "performance_weight": 10.0
        }
    
    score = 0
    reasons = []
    
    # Initialize score components
    location_score = 0
    category_score = 0
    volume_score = 0
    capacity_score = 0
    performance_score = 0
    
    # Get weights
    location_weight = weights.get("location_weight", 25.0)
    category_weight = weights.get("category_weight", 25.0)
    volume_weight = weights.get("volume_weight", 25.0)
    capacity_weight = weights.get("capacity_weight", 15.0)
    performance_weight = weights.get("performance_weight", 10.0)
    
    # 1. Location match
    market_location = market.get("location", "")
    if location and market_location and location.lower() == market_location.lower():
        location_score = location_weight
        score += location_weight
        reasons.append("Location matches")
    else:
        reasons.append("Location mismatch")
    
    # 2. Category match with fuzzy matching (case-insensitive substring)
    market_category = market.get("category_supported") or market.get("domain_expertise") or "Other"
    category_match = False
    
    if category and market_category:
        # Fuzzy match: check if category is in market_category or vice versa
        category_lower = category.lower()
        market_cat_lower = market_category.lower()
        if (category_lower in market_cat_lower or 
            market_cat_lower in category_lower or 
            category_lower == market_cat_lower):
            category_match = True
    
    if category_match:
        category_score = category_weight
        score += category_weight
        reasons.append(f"Category matches ({market_category})")
    else:
        reasons.append(f"Category: {category} vs SNP: {market_category}")
    
    # 3. Volume match
    if quantity:
        min_vol = market.get("min_volume", 0)
        max_vol = market.get("max_volume", float('inf'))
        if min_vol <= quantity <= max_vol:
            volume_score = volume_weight
            score += volume_weight
            reasons.append(f"Volume {quantity} fits range")
        elif quantity < min_vol:
            volume_score = int(volume_weight * (quantity / min_vol)) if min_vol > 0 else 0
            score += volume_score
            gap = min_vol - quantity
            reasons.append(f"Volume below minimum ({gap} gap)")
        else:
            reasons.append(f"Volume exceeds capacity")
    
    # 4. Operational Capacity Availability
    capacity = market.get("operational_capacity", 100)
    current_load = market.get("current_load", 0)
    available_capacity = capacity - current_load
    capacity_utilization = (current_load / capacity * 100) if capacity > 0 else 100
    
    if capacity_utilization < 70:
        capacity_score = capacity_weight  # Good availability
        reasons.append("SNP has good capacity")
    elif capacity_utilization < 90:
        capacity_score = capacity_weight * 0.67  # Moderate availability
        reasons.append("SNP has moderate capacity")
    else:
        capacity_score = capacity_weight * 0.33  # Low availability
        reasons.append("SNP near capacity limit")
    
    score += capacity_score
    
    # 5. Transaction Performance Score
    transaction_score = market.get("transaction_score", 0.0)
    performance_score = (transaction_score / 100) * performance_weight
    score += performance_score
    
    if transaction_score >= 90:
        reasons.append("Excellent SNP performance history")
    elif transaction_score >= 75:
        reasons.append("Good SNP performance history")
    else:
        reasons.append("Average SNP performance")
    
    reason_text = "; ".join(reasons)
    
    # Score breakdown for explainable AI
    breakdown = {
        'location_score': round(location_score, 2),
        'category_score': round(category_score, 2),
        'volume_score': round(volume_score, 2),
        'capacity_score': round(capacity_score, 2),
        'performance_score': round(performance_score, 2),
        'total_score': round(score, 2),
        'capacity_utilization': round(capacity_utilization, 1),
        'transaction_performance': transaction_score,
        'available_slots': available_capacity,
        'weights_used': weights
    }
    
    return score, reason_text, breakdown

def recommend_market_simple(
    markets: List[dict],
    category: str,
    quantity: Optional[float],
    location: Optional[str],
    weights: dict = None
) -> Tuple[Optional[dict], str, dict]:
    """Recommend best matching SNP (Seller Network Participant) with intelligent scoring
    
    Args:
        markets: List of available SNPs
        category: Product category
        quantity: Production volume
        location: MSME location
        weights: Configurable weights for scoring (optional)
    """
    
    if not markets:
        return None, "No SNPs available", {}
    
    # Score all SNPs
    best_market = None
    best_score = -1
    best_reason = ""
    best_breakdown = {}
    
    for market in markets:
        score, reason, breakdown = calculate_match_score(market, quantity, location, category, weights)
        
        if score > best_score:
            best_score = score
            best_market = market
            best_reason = reason
            best_breakdown = breakdown
    
    return best_market, best_reason, best_breakdown
