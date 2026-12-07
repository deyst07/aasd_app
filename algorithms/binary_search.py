def minimum_price(prices, required_count):
    
    if required_count < 1 or len(prices) < required_count:
        
        return None

    left, right = 0, len(prices) - 1
    answer = prices[-1]
    while left <= right:
        middle = (left + right) // 2
        if middle + 1 >= required_count:
            answer = prices[middle]
            right = middle - 1
        else:
            left = middle + 1
    
    return round(float(answer), 2)
