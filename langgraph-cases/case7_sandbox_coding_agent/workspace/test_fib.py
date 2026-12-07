"""用 assert 验证 fibonacci 的实现。"""
from fib import fibonacci


def test_known_values():
    expected = [0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55]
    for n, value in enumerate(expected):
        assert fibonacci(n) == value, f"F({n}) 应为 {value}"


def test_larger_value():
    assert fibonacci(20) == 6765
    assert fibonacci(30) == 832040


def test_negative_raises_value_error():
    for n in (-1, -5, -100):
        try:
            fibonacci(n)
        except ValueError:
            pass
        else:
            raise AssertionError(f"fibonacci({n}) 应抛出 ValueError")


if __name__ == "__main__":
    test_known_values()
    test_larger_value()
    test_negative_raises_value_error()
    print("所有测试通过")
