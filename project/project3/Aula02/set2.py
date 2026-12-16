c1 = {4, 2, 1, 100, 5, 1, 1, 3, 3}
print("Conjunto c1:", c1)
print()

c2 = {100, 3, 3 , 4, 4, 5, 3, 3}
print("Conjunto c2:", c2)
print()

print("Interseção")
c3 = c1 & c2
print(c3)
print()

print("Interseção")
c3 = c1.intersection(c2)
print(c3)
print()

print("União")
c3 = c1 | c2
print(c3)
print()

print("União")
c3 = c1.union(c2)
print(c3)
print()

print("Diferença")
c3 = c1 - c2
print(c3)
print()

print("Diferença")
c3 = c1.difference(c2)
print(c3)
print()