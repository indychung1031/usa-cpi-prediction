
def normalize_weights(weights, changed_key, target_sum=100.0):
    """
    Adjusts other weights to maintain a target sum when one weight is changed.
    
    :param weights: Dict of weights {key: value}
    :param changed_key: The key that was just modified
    :param target_sum: The total sum to maintain (default 100)
    :return: Updated weights dictionary
    """
    new_weights = weights.copy()
    new_val = new_weights[changed_key]
    
    # Calculate the remaining pool to distribute
    remaining_pool = target_sum - new_val
    
    # Get current sum of *other* weights
    other_keys = [k for k in new_weights.keys() if k != changed_key]
    current_others_sum = sum(new_weights[k] for k in other_keys)
    
    if current_others_sum == 0:
        # If others are all 0, distribute equally
        distribute_val = remaining_pool / len(other_keys) if other_keys else 0
        for k in other_keys:
            new_weights[k] = distribute_val
    else:
        # Proportional adjustment
        for k in other_keys:
            new_weights[k] = (new_weights[k] / current_others_sum) * remaining_pool
            
    return new_weights

