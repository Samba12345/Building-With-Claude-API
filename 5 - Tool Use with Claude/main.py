def greeting():
    print("Hi there")

######
#greeting function was written manually before calling API asking to write calculate_pi in 005_text_editor_tool.py
######

def calculate_pi(digits=5):
    """
    Calculate pi to the specified number of digits using the Leibniz formula
    and the Machin-like formula for better convergence.
    
    Uses the Machin formula: pi/4 = 4*arctan(1/5) - arctan(1/239)
    
    Args:
        digits: Number of decimal digits of precision (default: 5)
    
    Returns:
        float: Approximation of pi
    """
    def arctan(x, num_terms):
        """Calculate arctan using Taylor series expansion"""
        result = 0
        x_squared = x * x
        numerator = x
        for n in range(num_terms):
            sign = (-1) ** n
            result += sign * numerator / (2 * n + 1)
            numerator *= x_squared
        return result
    
    # Use more terms for higher precision
    # For 5 digits, we need enough iterations to converge
    num_terms = 500
    
    # Machin's formula: pi/4 = 4*arctan(1/5) - arctan(1/239)
    pi_over_4 = 4 * arctan(1/5, num_terms) - arctan(1/239, num_terms)
    pi_approx = 4 * pi_over_4
    
    # Round to the specified number of digits
    return round(pi_approx, digits)
