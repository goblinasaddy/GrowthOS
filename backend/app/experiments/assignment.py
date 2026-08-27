import hashlib

def assign_customer_to_experiment(
    experiment_id: str,
    customer_id: str,
    traffic_percentage: float = 20.0
) -> str:
    """
    Deterministic assignment function.
    
    hash(experiment_id + customer_id) mod 100
    
    Returns:
    - "VARIANT" if in variant bucket
    - "CONTROL" if in control bucket
    - "EXCLUDED" if outside allocated traffic percentage
    """
    combined_key = f"{experiment_id}_{customer_id}".encode("utf-8")
    hash_val = int(hashlib.md5(combined_key).hexdigest(), 16) % 100
    
    if hash_val < traffic_percentage:
        # Split allocated traffic 50/50 between CONTROL and VARIANT
        if (hash_val % 2) == 0:
            return "VARIANT"
        else:
            return "CONTROL"
    else:
        return "EXCLUDED"
