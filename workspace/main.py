def print_triangle(rows):
    """Print a triangle of * with the given number of rows."""
    for i in range(1, rows + 1):
        print(' ' * (rows - i) + '*' * (2 * i - 1))


if __name__ == "__main__":
    print_triangle(5)