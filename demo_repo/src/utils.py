# src/utils.py

def parse_numbers(text: str):
    """Parse text of comma-separated values into list of floats.

    Note: contains an intentional bug — it strips whitespace incorrectly for empty values.
    """
    parts = text.split(',')
    nums = []
    for p in parts:
        p = p.strip()
        if p == '':
            # bug: skip, but should treat as zero or raise depending on context
            continue
        try:
            nums.append(float(p))
        except ValueError:
            # ignore invalid values
            continue
    return nums
