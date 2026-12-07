"""Fibonacci 数列实现。"""


def fibonacci(n):
    """返回第 n 个 Fibonacci 数（F(0)=0, F(1)=1）。

    n < 0 时抛出 ValueError。
    """
    if not isinstance(n, int) or isinstance(n, bool):
        raise TypeError("n 必须是整数")
    if n < 0:
        raise ValueError("n 不能为负数")

    a, b = 0, 1
    for _ in range(n):
        a, b = b, a + b
    return a
