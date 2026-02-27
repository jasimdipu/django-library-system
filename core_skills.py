import random
rand_list = [random.randint(1, 20) for i in range(0, 10)]

print(rand_list)

list_comprehension_below_10 = [i for i in rand_list if i < 10]
print(list_comprehension_below_10)

def func(numbers):
	return numbers < 10

list_comprehension_below_10 = filter(func, rand_list)
print(list(list_comprehension_below_10))