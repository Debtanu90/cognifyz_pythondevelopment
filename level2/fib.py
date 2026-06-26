def fibonacci(n):
    a, b = 0, 1
    series = [] 
    for _ in range(n):
        series.append(a)
        a, b = b, a+b
    return series

n_terms = int(input("Enter the number of terms: "))
print("Fibonacci Series:",fibonacci(n_terms))
