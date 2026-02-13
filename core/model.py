
class CPIModel:
    def __init__(self, base_cpi=315.0):
        self.base_cpi = base_cpi

    def normalize_indicators(self, data):
        """
        Normalizes raw indicator values into a % impact factor relative to a baseline.
        This is a simplified heuristic model.
        """
        factors = {}
        
        # Cleveland Fed: 1% change = 1% impact
        try:
            # We now have both cpi_mom and pce_mom. We'll use cpi_mom as primary.
            factors['cleveland'] = data['cleveland']['cpi_mom'] / 100
        except:
            factors['cleveland'] = 0.0 # Neutral

        # Manheim: 200 is baseline. Every 1 point above is +0.05% pressure
        try:
            factors['manheim'] = ((data['manheim']['value'] - 200) / 200) * 0.05
        except:
            factors['manheim'] = 0

        # Energy: $3.00/gal baseline.
        try:
            factors['gas'] = ((data['gas']['national_regular'] - 3.0) / 3.0) * 0.05
        except:
            factors['gas'] = 0

        # Rent: YoY change / 12 for monthly impact estimate
        try:
            factors['rent'] = (data['rent']['yoy_change'] / 100) / 12
        except:
            factors['rent'] = 0

        # ISM: 50 is neutral. Every point above is inflationary.
        try:
            factors['ism'] = ((data['ism']['services_prices'] - 50) / 50) * 0.005
        except:
            factors['ism'] = 0

        return factors

    def predict_cpi(self, data, weights, current_base_cpi=None):
        """
        Calculates the predicted CPI based on weighted factors.
        """
        base = current_base_cpi if current_base_cpi is not None else self.base_cpi
        factors = self.normalize_indicators(data)
        
        total_weight = sum(weights.values())
        if total_weight == 0:
            return base, 0.0

        weighted_sum = sum(factors[k] * weights.get(k, 0) for k in factors)
        predicted_mom = weighted_sum / (total_weight / 100) # Weights are in % scale (sum=100)
        
        # Adjust predicted_mom to be a fraction (e.g., 0.003 for 0.3%)
        # Actually total_weight is 100, so weighted_sum / 100 is already the fraction-weighted value.
        predicted_mom_fraction = weighted_sum / total_weight
        
        predicted_cpi_value = base * (1 + predicted_mom_fraction)
        
        return predicted_cpi_value, predicted_mom_fraction
