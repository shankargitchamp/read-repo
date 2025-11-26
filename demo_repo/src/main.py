from .utils import parse_numbers


def compute_average(text: str) -> float:
    """Parse comma-separated numbers and return the average."""
    nums = parse_numbers(text)
    if not nums:
        raise ValueError('no numbers')
    return sum(nums) / len(nums)


if __name__ == '__main__':
    s = input('Enter numbers comma separated: ')
    print(compute_average(s))
