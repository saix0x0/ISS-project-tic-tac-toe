def calculate_elo(r_a, r_b, result, k=32):
   
    e_a = 1 / (1 + 10 ** ((r_b - r_a) / 400))
    e_b = 1 / (1 + 10 ** ((r_a - r_b) / 400))


    new_a = r_a + k * (result - e_a)
    new_b = r_b + k * ((1 - result) - e_b)

    return round(new_a), round(new_b)